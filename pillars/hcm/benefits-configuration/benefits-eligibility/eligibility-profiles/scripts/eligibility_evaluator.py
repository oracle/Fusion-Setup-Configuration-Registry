#!/usr/bin/env python3
"""Resolve imported profiles and a primary person assignment, then evaluate eligibility."""

from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import sys
import urllib.parse
from typing import Any

import excel_to_plan_copy_package
import plan_copy_import
from benefits_rest_client_compat import rest_client_compat as rest_client_common


HCM_ROOT = "/hcmRestApi/resources/11.13.18.05"
PROFILE_PATH = HCM_ROOT + "/eligibilityProfilesLOV"
PERSON_PATH = HCM_ROOT + "/personHeaders"
EVALUATION_PATH = HCM_ROOT + "/formulaEvaluations"
EVALUATION_ACTION_PATH = EVALUATION_PATH + "/action/evaluateEligibility"
RESULT_TYPES = ("L", "OPE", "ED", "FC", "IP")
ADF_ITEM_MEDIA_TYPE = "application/vnd.oracle.adf.resourceitem+json"
ADF_ACTION_MEDIA_TYPE = "application/vnd.oracle.adf.action+json"


class EligibilityEvaluationError(RuntimeError):
    """A fail-closed post-import eligibility evaluation error."""


def _positive_id(value: Any, label: str) -> int:
    try:
        number = int(value)
    except (TypeError, ValueError) as exc:
        raise EligibilityEvaluationError(f"Fusion did not return a valid {label}.") from exc
    if number < 1:
        raise EligibilityEvaluationError(f"Fusion did not return a valid {label}.")
    return number


def _collection_path(path: str, **parameters: Any) -> str:
    query = urllib.parse.urlencode(
        [(key, str(value)) for key, value in parameters.items() if value is not None]
    )
    return path + ("?" + query if query else "")


def _items(response: plan_copy_import.HttpResult, label: str) -> list[dict[str, Any]]:
    body = response.body
    rows = body.get("items") if isinstance(body, dict) else None
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise EligibilityEvaluationError(f"Fusion returned an invalid {label} response.")
    return rows


def resolve_profiles(
    session: plan_copy_import.FusionSession,
    profile_names: list[str],
    effective_date: str,
) -> list[dict[str, Any]]:
    resolved = []
    for requested_name in profile_names:
        name = requested_name.strip()
        if not name:
            raise EligibilityEvaluationError("Eligibility profile names must not be empty.")
        response = session.request(
            "GET",
            _collection_path(
                PROFILE_PATH,
                finder=f"findByName;Name={name}",
                effectiveDate=effective_date,
                fields="EligyPrflId,Name,ProfileType,StatCd,AsmtToUseCd",
                onlyData="true",
                limit=2,
            ),
            expected={200},
            stage="resolve-eligibility-profile",
        )
        matches = [
            row for row in _items(response, "eligibility profile")
            if row.get("Name") == name
            and row.get("ProfileType") == "PRTP"
            and row.get("StatCd") == "A"
        ]
        if len(matches) != 1:
            raise EligibilityEvaluationError(
                f"Expected one active participant eligibility profile named {name!r}; "
                f"Fusion returned {len(matches)}."
            )
        row = matches[0]
        resolved.append(
            {
                "profileId": _positive_id(row.get("EligyPrflId"), "eligibility profile ID"),
                "profileName": name,
            }
        )
    return resolved


def _adf_literal(value: str) -> str:
    return value.replace("'", "''")


def resolve_person(
    session: plan_copy_import.FusionSession,
    person_name: str,
    effective_date: str,
    person_number: str | None = None,
) -> dict[str, Any]:
    name = person_name.strip()
    if not name:
        raise EligibilityEvaluationError("Person name must not be empty.")
    response = session.request(
        "GET",
        _collection_path(
            PERSON_PATH,
            q=f"DisplayName='{_adf_literal(name)}' and PrimaryFlag='Y'",
            effectiveDate=effective_date,
            fields=(
                "PersonId,PersonNumber,DisplayName,AssignmentId,AssignmentNumber,"
                "AssignmentName,PrimaryFlag"
            ),
            onlyData="true",
            limit=20,
        ),
        expected={200},
        stage="resolve-person",
    )
    matches = [row for row in _items(response, "person") if row.get("DisplayName") == name]
    if person_number:
        matches = [row for row in matches if str(row.get("PersonNumber")) == person_number]
    if len(matches) != 1:
        suffix = " Supply --person-number to disambiguate." if len(matches) > 1 else ""
        raise EligibilityEvaluationError(
            f"Expected one primary assignment for person {name!r}; Fusion returned "
            f"{len(matches)}.{suffix}"
        )
    row = matches[0]
    return {
        "personId": _positive_id(row.get("PersonId"), "person ID"),
        "personName": name,
        "personNumber": str(row.get("PersonNumber") or ""),
        "assignmentId": _positive_id(row.get("AssignmentId"), "assignment ID"),
        "assignmentNumber": str(row.get("AssignmentNumber") or ""),
        "assignmentName": str(row.get("AssignmentName") or ""),
    }


def _detail_bytes(
    session: plan_copy_import.FusionSession,
    request_id: int,
    data_id: int,
) -> bytes:
    path = (
        f"{EVALUATION_PATH}/{request_id}/child/formulaEvaluationResults/{data_id}"
        "/enclosure/MessageDetails"
    )
    return session.request(
        "GET",
        path,
        expected={200},
        stage="read-evaluation-detail",
        parse_json=False,
        accept="application/octet-stream",
    ).body


def _decoded_detail(contents: bytes) -> Any:
    text = contents.decode("utf-8", errors="replace").strip()
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


def read_results(
    session: plan_copy_import.FusionSession, request_id: int
) -> dict[str, list[Any]]:
    results: dict[str, list[Any]] = {}
    for result_type in RESULT_TYPES:
        path = _collection_path(
            f"{EVALUATION_PATH}/{request_id}/child/formulaEvaluationResults",
            q=f"DataTypeCd='{result_type}'",
            fields="DataId,DataTypeCd,MessageText,Name,Value",
            onlyData="true",
            limit=200,
        )
        rows = _items(
            session.request(
                "GET", path, expected={200}, stage=f"read-evaluation-{result_type.lower()}"
            ),
            f"evaluation {result_type}",
        )
        details = []
        for row in rows:
            try:
                details.append(
                    _decoded_detail(
                        _detail_bytes(
                            session,
                            request_id,
                            _positive_id(row.get("DataId"), "evaluation result ID"),
                        )
                    )
                )
            except plan_copy_import.PlanCopyImportError as exc:
                if "HTTP 404" not in str(exc):
                    raise
                scalar = row.get("Value")
                if scalar in {None, ""}:
                    scalar = row.get("MessageText")
                if scalar not in {None, ""}:
                    details.append({"Name": row.get("Name"), "Value": scalar})
        results[result_type] = details
    return results


def _flatten(values: list[Any]) -> list[Any]:
    flattened = []
    for value in values:
        if isinstance(value, list):
            flattened.extend(value)
        elif isinstance(value, dict) and isinstance(value.get("items"), list):
            flattened.extend(value["items"])
        elif value is not None:
            flattened.append(value)
    return flattened


def _result_text(value: Any) -> str:
    return "" if value is None else str(value)


def summarize_profile(profile_name: str, results: dict[str, list[Any]]) -> dict[str, Any]:
    overall = _flatten(results.get("OPE", []))
    failed = _flatten(results.get("FC", []))
    inputs = _flatten(results.get("IP", []))
    outcome = next((item for item in overall if isinstance(item, dict)), {})
    eligible_flag = str(outcome.get("EligibleFlag") or "").upper()
    status = "Eligible" if eligible_flag in {"Y", "YES", "TRUE"} else (
        "Ineligible" if eligible_flag in {"N", "NO", "FALSE"} else
        str(outcome.get("EligibleMeaning") or "Unknown")
    )
    criteria_results = []
    for item in failed:
        if isinstance(item, dict):
            label = (
                item.get("IneligibleCriteria")
                or item.get("CriteriaName")
                or item.get("Name")
                or item.get("CriterionName")
            )
            criteria_results.append(
                {
                    "criterion": _result_text(label),
                    "expectedValue": _result_text(item.get("CriteriaValue")),
                    "actualValue": _result_text(item.get("PersonOrAssignmentValue")),
                }
            )
    return {
        "profileName": profile_name,
        "outcome": status,
        "reason": str(outcome.get("IneligReason") or ""),
        "criteriaResults": criteria_results,
        "inputParameterCount": len(inputs),
        "logAvailable": any(
            value is not None and value != "" for value in results.get("L", [])
        ),
    }


def evaluate_profiles(
    session: plan_copy_import.FusionSession,
    profiles: list[dict[str, Any]],
    person: dict[str, Any],
    effective_date: str,
) -> list[dict[str, Any]]:
    summaries = []
    for profile in profiles:
        created = session.request(
            "POST",
            EVALUATION_PATH,
            json_body={
                "AssignmentId": person["assignmentId"],
                "EligibilityProfileId": profile["profileId"],
                "RunTime": effective_date,
                "EvaluationType": "ORA_ELPRO",
            },
            content_type=ADF_ITEM_MEDIA_TYPE,
            expected={201},
            stage="create-evaluation-request",
            retry_auth=False,
        )
        request_id = _positive_id(
            created.body.get("EvaluationRequestId") if isinstance(created.body, dict) else None,
            "evaluation request ID",
        )
        session.request(
            "POST",
            EVALUATION_ACTION_PATH,
            json_body={
                "evaluationRequestId": request_id,
                "personId": person["personId"],
                "effectiveDate": effective_date,
                "evalType": "C",
            },
            content_type=ADF_ACTION_MEDIA_TYPE,
            expected={200, 204},
            stage="evaluate-eligibility",
            retry_auth=False,
        )
        summaries.append(summarize_profile(profile["profileName"], read_results(session, request_id)))
    return summaries


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Preview or run post-import eligibility evaluation in the selected environment.",
        allow_abbrev=False,
    )
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--zip", type=Path)
    source.add_argument(
        "--profile-name", action="append",
        help="Exact imported profile name from a verified native import result; repeat for each profile.",
    )
    parser.add_argument("--person-name", required=True)
    parser.add_argument("--person-number")
    parser.add_argument("--effective-date", default=date.today().isoformat())
    parser.add_argument("--properties", type=Path, required=True)
    parser.add_argument("--token-cache", type=Path, required=True)
    parser.add_argument("--approve-evaluation", action="store_true")
    parser.add_argument(
        "--completed-profile",
        action="append",
        default=[],
        help=(
            "Imported profile already verified as successfully evaluated during recovery; "
            "may be repeated."
        ),
    )
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--auth-code")
    parser.add_argument("--redirect-url")
    parser.add_argument("--callback-timeout", type=int, default=300)
    parser.add_argument("--force-login", action="store_true")
    parser.set_defaults(access_token=None, open_browser=True)
    args = parser.parse_args(argv)
    try:
        date.fromisoformat(args.effective_date)
    except ValueError as exc:
        parser.error("--effective-date must use YYYY-MM-DD.")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        props = plan_copy_import._oauth_properties(args.properties)
        target_origin = props["restBaseUrl"]
        session = plan_copy_import.FusionSession(props, args)
        if args.zip:
            _archive, _contents, import_objects = plan_copy_import._read_package(args.zip)
            profile_names = [item["name"] for item in import_objects["eligibilityProfiles"]]
        else:
            profile_names = [name.strip() for name in args.profile_name]
            if any(not name for name in profile_names) or len(set(profile_names)) != len(profile_names):
                raise EligibilityEvaluationError("Imported profile names must be nonempty and unique.")
        unknown_completed = sorted(set(args.completed_profile) - set(profile_names))
        if unknown_completed:
            raise EligibilityEvaluationError(
                "Completed profile is not present in the imported package: "
                + ", ".join(unknown_completed)
            )
        profile_names = [
            name for name in profile_names if name not in set(args.completed_profile)
        ]
        if not profile_names:
            raise EligibilityEvaluationError("No profiles remain to evaluate.")
        profiles = resolve_profiles(session, profile_names, args.effective_date)
        person = resolve_person(
            session, args.person_name, args.effective_date, args.person_number
        )
        common = {
            "targetEnvironment": target_origin,
            "personName": person["personName"],
            "personNumber": person["personNumber"],
            "assignmentNumber": person["assignmentNumber"],
            "effectiveDate": args.effective_date,
            "eligibilityProfiles": [item["profileName"] for item in profiles],
            "completedProfiles": list(dict.fromkeys(args.completed_profile)),
        }
        if not args.approve_evaluation:
            payload = {"event": "evaluation_preview_ready", **common, "requiresApproval": True}
        else:
            summaries = evaluate_profiles(session, profiles, person, args.effective_date)
            payload = {
                "event": "evaluation_completed",
                **common,
                "profileCount": len(summaries),
                "eligibleCount": sum(item["outcome"] == "Eligible" for item in summaries),
                "ineligibleCount": sum(item["outcome"] == "Ineligible" for item in summaries),
                "results": summaries,
            }
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0
    except (OSError, ValueError, EligibilityEvaluationError, plan_copy_import.PlanCopyImportError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
