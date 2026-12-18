"""Offline Learning Resources evidence gate. Never calls Fusion or grants approval.

The caller supplies a current assessment context independently of observations.
Evidence integrity is checked, not its truth or the caller's authorization.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import learning_resource_sets as resource_sets


DEPENDENCIES = {
    "redwood_enablement", "set_filtering", "resource_dff", "value_sets",
    "functional_access", "person_visibility", "locations", "lookups",
    "booking_search", "redwood_extension",
}
BASELINE = DEPENDENCIES - {"lookups", "booking_search", "redwood_extension"}
OUTCOMES = {"satisfied", "not_applicable", "change_proposed", "blocked", "unverified", "advisory"}
RESOURCES = {"learningClassrooms", "learningTrainingSuppliers", "learningInstructors"}
SET_FILTER_PROFILE = "ORA_WLF_LEARN_FILTER_BY_SET_MAPPING"
SET_FILTER_PATH = "/fscmRestApi/resources/11.13.18.05/profileOptions/" + SET_FILTER_PROFILE


def set_filter_disabled_by_404(observation, paths):
    """Local compatibility rule; never generalize a failed request to disabled."""
    if observation["dependency"] != "set_filtering":
        return False
    records = [load_json(path) for path in paths]
    lookups = [record for record in records if isinstance(record, dict)
               and record.get("evidenceType") == "profile_option_lookup"]
    if not lookups:
        return False
    require(len(records) == len(lookups) == 1, "Set profile lookup requires one evidence record")
    record = lookups[0]
    require(observation["provider"] == "core.fusion-api.apps-common.profile-options"
            and record.get("profileOptionCode") == SET_FILTER_PROFILE
            and record.get("method") == "GET" and record.get("path") == SET_FILTER_PATH,
            "Set profile lookup must identify the exact profile definition GET")
    require(record.get("target") == observation["target"]
            and record.get("scope") == observation["scope"]
            and timestamp(record.get("observedAt")) == timestamp(observation["observedAt"]),
            "Set profile lookup evidence scope or timestamp mismatch")
    status = record.get("httpStatus")
    require(status is None or (type(status) is int and 100 <= status <= 599),
            "Invalid Set profile HTTP status")
    if status == 404:
        return True
    if status != 200:
        require(observation["outcome"] in {"blocked", "unverified"},
                "Failed Set profile lookup cannot satisfy discovery")
    return False


class AssessmentError(ValueError):
    """Malformed, stale or mismatched evidence; fail the whole assessment."""


def complete_profile_items(response):
    if not isinstance(response, dict) or response.get("httpStatus") != 200:
        return None
    body = response.get("body")
    if not isinstance(body, dict) or body.get("hasMore") is not False:
        return None
    items = body.get("items")
    if (not isinstance(items, list) or not all(isinstance(item, dict) for item in items)
            or type(body.get("count")) is not int or body["count"] != len(items)
            or type(body.get("offset")) is not int or body["offset"] != 0):
        return None
    return items


def redwood_profile_decision(*, effective, site, user, product, principal=None):
    """Evaluate same-session provider reads; never infer precedence or write values.

    Each input wraps an exact profile collection response as httpStatus/body.
    The caller binds profile, target, principal and freshness through evidenceRefs.
    principal is the verified login principal, never a user-entered identity.
    """
    unknown = {"outcome": "unverified", "basis": "incomplete_profile_evidence",
               "effectiveValueVerified": False}

    def decision(value, basis, verified, level=None):
        profile = "ORA_WLF_LEARN_ADMIN_RESOURCES_VBCS_ENABLED"
        source = {"SITE": "at Site level", "USER": "at User level",
                  "PRODUCT": "at Product level"}.get(level,
                  "for the current session (source level not verified)")
        result = {"outcome": "satisfied" if value == "Y" else "advisory",
                  "basis": basis, "effectiveValueVerified": verified,
                  "enabled": value == "Y"}
        if value == "Y":
            override_note = (", with no applicable user or product override"
                             if basis.startswith("site_configuration_") else "")
            result["message"] = (
                "Learning Resources pages are configured as enabled for your account. "
                f"Profile option {profile} is set to Y {source}{override_note}. "
                "No configuration change is needed. "
                "This verifies configuration, not actual page visibility.")
        if value == "N":
            visibility = {
                "USER": "Redwood Learning Resources is explicitly disabled for this user; the pages may not be visible to this user.",
                "SITE": "Redwood Learning Resources is disabled at Site level; the pages may not be visible to users unless an applicable override enables them.",
            }.get(level, "Redwood Learning Resources is disabled for the current session; the pages may not be visible to this user. The source level has not been verified.")
            result["message"] = (f"Profile option {profile} is set to N {source}. "
                + visibility + " Resource creation can continue when other checks pass. Recommend setting ORA_WLF_LEARN_ADMIN_RESOURCES_VBCS_ENABLED to Y before proceeding; this is not a creation blocker. This verifies configuration, not actual page visibility.")
        return result

    rows = complete_profile_items

    current = rows(effective)
    if current is None or len(current) > 1:
        return unknown
    if current:
        value = current[0].get("ProfileOptionValue")
        if value not in {"Y", "N"}:
            return unknown
        return decision(value, "effective_profile_value", True,
                        current[0].get("LevelName"))
    site_rows, user_rows, product_rows = rows(site), rows(user), rows(product)
    # Product applicability is not established by this adapter. Keep complete
    # reads mandatory and never infer a product from the profile's owner.
    if (site_rows is None or len(site_rows) != 1
            or user_rows is None or product_rows != []
            or site_rows[0].get("LevelValue") != "SITE"):
        return unknown
    value = site_rows[0].get("ProfileOptionValue")
    if value not in {"Y", "N"}:
        return unknown
    selected = None
    if user_rows:
        if (not isinstance(principal, dict) or principal.get("active") is not True
                or not text(principal.get("userName"))
                or principal["userName"] != principal["userName"].strip()):
            return unknown
        seen = set()
        for row in user_rows:
            name = row.get("UserName")
            if (not text(name) or name != name.strip()
                    or name.casefold() in seen
                    or row.get("ProfileOptionValue") not in {"Y", "N"}):
                return unknown
            seen.add(name.casefold())
            # Case-only differences require authoritative identity resolution.
            if name.casefold() == principal["userName"].casefold():
                if name != principal["userName"]:
                    return unknown
                selected = row
    if selected is not None:
        result = decision(selected["ProfileOptionValue"],
                          "authenticated_user_configuration", False, "USER")
    else:
        basis = ("site_configuration_without_applicable_overrides" if user_rows
                 else "site_configuration_without_overrides")
        result = decision(value, basis, False, "SITE")
    result["diagnostic"] = "Effective-value API returned no row; complete configured-value reads were used."
    return result


def supplier_dff_decision(*, metadata_verified, required_segments,
                          supplied_values, setup_change_requested=False):
    """Decide applicability from resource-scoped evidence, not child existence.

    Caller resolves applicable business segments (excluding generated keys).
    This helper does not verify metadata or authorize setup/deployment.
    """
    if type(metadata_verified) is not bool or type(setup_change_requested) is not bool:
        raise ValueError("DFF evidence and change flags must be boolean")
    if not isinstance(required_segments, list) or not all(isinstance(s, str) and s.strip() for s in required_segments):
        raise ValueError("Required segments must be a list of business segment names")
    if not isinstance(supplied_values, dict):
        raise ValueError("Supplied DFF values must be an object")
    if not metadata_verified:
        return {"outcome": "unverified", "validateValues": False, "verifyDeployment": False}
    if setup_change_requested:
        return {"outcome": "change_proposed", "validateValues": True, "verifyDeployment": True}
    if required_segments or supplied_values:
        return {"outcome": "validation_required", "validateValues": True, "verifyDeployment": False}
    return {"outcome": "not_applicable", "validateValues": False, "verifyDeployment": False}


def require(condition, message):
    if not condition:
        raise AssessmentError(message)


def fields(value, required, label):
    require(isinstance(value, dict) and set(value) == set(required.split()),
            f"Invalid {label} fields")


def text(value):
    return isinstance(value, str) and bool(value.strip())


def strings(values, label, nonempty=True):
    require(isinstance(values, list) and (bool(values) or not nonempty)
            and all(text(v) for v in values), f"Invalid {label}")
    require(len(set(values)) == len(values), f"Duplicate {label}")


def timestamp(value):
    require(text(value), "Missing timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise AssessmentError("Invalid timestamp") from None
    require(parsed.tzinfo is not None, "Timestamp needs an explicit timezone")
    return parsed


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def identity(document, context):
    require(type(document.get("schemaVersion")) is int and document["schemaVersion"] == 1,
            "Unsupported schemaVersion")
    for key in ("runId", "target", "requestFingerprint"):
        require(text(document.get(key)) and document[key] == context[key],
                f"Mismatched {key}")
    require(re.fullmatch(r"[a-f0-9]{64}", document["requestFingerprint"]) is not None,
            "Invalid requestFingerprint")


def verify_evidence(refs, root):
    require(isinstance(refs, list), "Invalid evidenceRefs")
    seen, verified = set(), []
    for ref in refs:
        fields(ref, "path sha256", "evidence reference")
        require(text(ref["path"]) and isinstance(ref["sha256"], str)
                and re.fullmatch(r"[a-f0-9]{64}", ref["sha256"]) is not None,
                "Invalid evidence reference")
        relative = Path(ref["path"])
        require(not relative.is_absolute() and not relative.drive, "Evidence path must be relative")
        path = (root / relative).resolve()
        require(path.is_relative_to(root) and path.is_file(), "Missing or unsafe evidence file")
        require(path not in seen, "Duplicate evidence file")
        seen.add(path)
        require(hashlib.sha256(path.read_bytes()).hexdigest() == ref["sha256"],
                "Changed evidence file; reassess before preview")
        verified.append(path)
    return verified


def pending_person_visibility_only(evidence):
    """Recognize unresolved row references, never denied/failed access."""
    resource = evidence.get("resourceType")
    expected = {"security_profile_scope_not_satisfied", "scope:row_person_visibility_missing"}
    if resource == "learningInstructors":
        expected.add("instructor_person_visibility_not_satisfied")
    rows = evidence.get("rowIds", [])
    visibility = evidence.get("personVisibility", [])
    allowed = {("missing", "none"), ("satisfied", "workersLov")}
    if resource in {"learningTrainingSuppliers", "learningClassrooms"}:
        allowed.add(("not_applicable", "none"))
    return (resource in RESOURCES and evidence.get("outcome") == "blocked"
            and evidence.get("privilegeOutcome") == "satisfied"
            and evidence.get("scopeOutcome") == "missing"
            and set(evidence.get("diagnostics", [])) == expected
            and isinstance(rows, list) and bool(rows)
            and isinstance(visibility, list) and len(visibility) == len(rows)
            and all(isinstance(v, dict) for v in visibility)
            and {v.get("rowId") for v in visibility} == set(rows)
            and all((v.get("status"), v.get("source")) in allowed for v in visibility)
            and any(v.get("status") == "missing" for v in visibility))


def verify_functional_access_evidence(observation, paths, context, *, pre_intake=False):
    """Verify composite evidence; only intake may defer an unselected person.

    The normal foundation evaluation never enables this exception and continues
    to require the complete composite before proposal or loading.
    """
    if observation["dependency"] != "functional_access":
        return False
    pending_person = pre_intake and observation["outcome"] == "blocked"
    if observation["outcome"] != "satisfied" and not pending_person:
        return False
    require(observation["provider"] == "learning_resources_access_assessment",
            "Satisfied functional access requires composite assessor evidence")
    require(len(paths) == 1, "Functional access requires one composite evidence object")
    try:
        evidence = load_json(paths[0])
    except (OSError, ValueError, TypeError):
        raise AssessmentError("Unreadable functional access evidence") from None
    required = {"schemaVersion", "evidenceType", "target", "resourceType", "rowIds", "principal",
                "requiredPrivileges", "privilegeOutcome", "scopeOutcome", "personVisibility",
                "assignedRoleEvidence", "securityProfileScopeResults", "outcome", "diagnostics",
                "evidenceTimestamp", "nextAction"}
    require(isinstance(evidence, dict) and set(evidence) == required,
            "Invalid functional access evidence fields")
    require(evidence["schemaVersion"] == 1 and evidence["evidenceType"] == "learning_resources_access_assessment",
            "Unsupported functional access evidence")
    require(evidence["target"] == context["target"] == observation["target"],
            "Functional access target mismatch")
    require(evidence["outcome"] == observation["outcome"], "Functional access outcome mismatch")
    require(evidence["privilegeOutcome"] == "satisfied", "Functional privileges are not satisfied")
    if pending_person:
        require(pending_person_visibility_only(evidence),
                "Only unresolved person references may be deferred at intake")
    else:
        require(evidence["scopeOutcome"] == "satisfied",
                "Functional access components are not satisfied")
    require(isinstance(evidence["principal"], dict) and text(evidence["principal"].get("userName"))
            and evidence["principal"].get("active") is True,
            "Functional access principal is not verified")
    require(isinstance(evidence["assignedRoleEvidence"], list) and evidence["assignedRoleEvidence"],
            "Functional access role assignment evidence is missing")
    require(isinstance(evidence["securityProfileScopeResults"], list)
            and any(item.get("compliant") is True for item in evidence["securityProfileScopeResults"]
                    if isinstance(item, dict)),
            "Functional access profile scope readback is missing")
    require(set(evidence["requiredPrivileges"]) == {"WLF_MANAGE_TRAINING_RESOURCES",
                                                     "WLF_MANAGE_TRAINING_RESOURCES_DATA"},
            "Functional access privilege evidence is incomplete")
    require(set(evidence["rowIds"]) == set(observation["rowIds"]),
            "Functional access row scope mismatch")
    require(timestamp(evidence["evidenceTimestamp"]) == timestamp(observation["observedAt"]),
            "Functional access evidence timestamp mismatch")
    return True


def evaluate(context, assessment, evidence_root, *, now=None):
    """Return row readiness; valid unresolved mandatory checks block only their rows."""
    fields(context, "schemaVersion runId target requestFingerprint observedAfter rows", "context")
    identity(context, context)
    cutoff = timestamp(context["observedAfter"])
    current = now or datetime.now(timezone.utc)
    require(cutoff <= current, "Assessment context is in the future")
    fields(assessment, "schemaVersion runId target requestFingerprint observations", "assessment")
    identity(assessment, context)
    root = Path(evidence_root).resolve()
    require(root.is_dir(), "Missing evidence root")
    require(isinstance(context["rows"], list) and context["rows"], "Missing row scope")
    expected, row_order, resource_types = {}, [], {}
    for row in context["rows"]:
        fields(row, "rowId resourceType requirements", "row")
        require(text(row["rowId"]) and row["rowId"] not in row_order, "Invalid or duplicate rowId")
        require(row["resourceType"] in RESOURCES, "Unsupported resourceType")
        row_order.append(row["rowId"])
        resource_types[row["rowId"]] = row["resourceType"]
        require(isinstance(row["requirements"], list), "Missing requirements")
        dependencies = set()
        for check in row["requirements"]:
            fields(check, "dependency scope mandatory", "requirement")
            require(check["dependency"] in DEPENDENCIES and text(check["scope"])
                    and type(check["mandatory"]) is bool, "Invalid requirement")
            # Baseline assessment itself is mandatory, including evidence of non-applicability.
            require(check["dependency"] not in BASELINE or check["mandatory"],
                    "Baseline assessment cannot be waived")
            key = (row["rowId"], check["dependency"], check["scope"])
            require(key not in expected, "Duplicate requirement")
            expected[key] = check["mandatory"]
            dependencies.add(check["dependency"])
        require(BASELINE <= dependencies, "Incomplete baseline coverage")

    require(isinstance(assessment["observations"], list), "Invalid observations")
    seen, unresolved, notices, set_filtering_decisions = set(), [], [], []
    for observation in assessment["observations"]:
        fields(observation, "dependency scope mandatory applicable provider target observedAt rowIds "
               "evidenceRefs outcome reason nextAction", "observation")
        dependency = observation["dependency"]
        require(dependency in DEPENDENCIES and text(observation["scope"]), "Invalid observation scope")
        require(type(observation["mandatory"]) is bool, "Invalid mandatory flag")
        applicable = observation["applicable"]
        require(applicable is None or type(applicable) is bool, "Invalid applicability")
        outcome = observation["outcome"]
        require(outcome in OUTCOMES, "Invalid outcome")
        require(outcome != "advisory" or dependency == "redwood_enablement",
                "Only verified Redwood disablement can be advisory")
        require(all(text(observation[k]) for k in ("provider", "reason")), "Missing provider or reason")
        require(observation["target"] == context["target"], "Mismatched observation target")
        require(cutoff <= timestamp(observation["observedAt"]) <= current, "Stale or future observation")
        strings(observation["rowIds"], "affected rows")
        verified_paths = verify_evidence(observation["evidenceRefs"], root)
        verify_functional_access_evidence(observation, verified_paths, context)
        if dependency == 'set_filtering':
            set_records = [load_json(path) for path in verified_paths]
            decisions = [record for record in set_records if isinstance(record, dict)
                         and record.get('evidenceType') == resource_sets.EVIDENCE_TYPE]
            if decisions:
                require(len(decisions) == 1, 'Ambiguous combined Set profile evidence')
                record = decisions[0]
                require(record.get('target') == observation['target'] and record.get('scope') == observation['scope']
                        and record.get('observedAt') == observation['observedAt'], 'Set evidence binding mismatch')
                principals = []
                for access_obs in assessment['observations']:
                    if access_obs['dependency'] == 'functional_access' and set(observation['rowIds']).intersection(access_obs['rowIds']):
                        access_paths = verify_evidence(access_obs['evidenceRefs'], root)
                        verify_functional_access_evidence(access_obs, access_paths, context)
                        principals.append((set(access_obs['rowIds']), load_json(access_paths[0]).get('principal')))
                require(principals and set(observation['rowIds']) <= set().union(*(rows for rows, _ in principals))
                        and all(principal == record.get('principal') and isinstance(principal, dict)
                                and principal.get('active') is True for _, principal in principals),
                        'Set evidence principal mismatch')
                decision = resource_sets.decide(record.get('profiles', {}))
                require(record.get('enabled') is decision['enabled']
                        and record.get('omitResourceSet') is decision['omitResourceSet'], 'Set decision differs from provider evidence')
                outcome, applicable = decision['outcome'], True if decision['outcome'] == 'satisfied' else None
                set_filtering_decisions.append({**{k: decision[k] for k in ('enabled', 'omitResourceSet', 'basis')},
                    'rowIds': list(observation['rowIds']), 'scope': observation['scope'],
                    'reason': decision['message'], 'evidenceRefs': observation['evidenceRefs']})
        if set_filter_disabled_by_404(observation, verified_paths):
            outcome, applicable = "satisfied", True
            set_filtering_decisions.append({
                "rowIds": list(observation["rowIds"]), "scope": observation["scope"],
                "enabled": False, "basis": "profile_definition_http_404",
                "httpStatus": 404, "omitResourceSet": True,
                "reason": "Set filtering considered disabled because the profile lookup returned HTTP 404",
                "evidenceRefs": observation["evidenceRefs"],
            })
        resolved = outcome in {"satisfied", "not_applicable", "advisory"}
        if resolved:
            require(observation["evidenceRefs"], "Resolved assessment needs evidence")
            require(applicable is (outcome != "not_applicable"), "Outcome conflicts with applicability")
        else:
            require(applicable is not False, "Use not_applicable with evidence, not an unresolved outcome")
            require(text(observation["nextAction"]), "Unresolved assessment needs nextAction")
        require(isinstance(observation["nextAction"], str), "Invalid nextAction")
        for row_id in observation["rowIds"]:
            key = (row_id, dependency, observation["scope"])
            require(key in expected and key not in seen, "Unexpected or duplicate observation")
            always_applies = dependency in {"redwood_enablement", "set_filtering", "functional_access"}
            always_applies |= dependency == "locations" and resource_types[row_id] == "learningClassrooms"
            always_applies |= dependency == "person_visibility" and resource_types[row_id] == "learningInstructors"
            require(not always_applies or outcome != "not_applicable",
                    "Required resource assessment cannot be marked not applicable")
            require(expected[key] == observation["mandatory"], "Mandatory assessment cannot be downgraded")
            seen.add(key)
            if outcome == "advisory":
                notices.append({"rowId": row_id, "dependency": dependency,
                                "scope": observation["scope"], "outcome": outcome,
                                "reason": observation["reason"], "nextAction": observation["nextAction"]})
            if not resolved:
                item = {"rowId": row_id, "dependency": dependency, "scope": observation["scope"],
                        "outcome": outcome, "nextAction": observation["nextAction"]}
                (unresolved if expected[key] else notices).append(item)

    for row_id, dependency, scope in sorted(set(expected) - seen):
        item = {"rowId": row_id, "dependency": dependency, "scope": scope,
                "outcome": "unverified", "nextAction": "Obtain the missing provider assessment"}
        (unresolved if expected[(row_id, dependency, scope)] else notices).append(item)
    blocked = {item["rowId"] for item in unresolved}
    eligible = [row for row in row_order if row not in blocked]
    return {"schemaVersion": 1, "status": "blocked" if blocked else "assessed",
            "runId": context["runId"], "target": context["target"],
            "requestFingerprint": context["requestFingerprint"],
            "contextFingerprint": fingerprint(context), "assessmentFingerprint": fingerprint(assessment),
            "eligibleRowIds": eligible, "blockedRowIds": [row for row in row_order if row in blocked],
            "issues": unresolved, "notices": notices,
            "setFilteringDecisions": set_filtering_decisions,
            "executionAuthorized": False, "businessReadinessVerified": False}


def validate_security_selections(returned_types, selections):
    """Check local handoff completeness, never grant or verify a security assignment.

    returned_types must come from the provider's current role-mapping response.
    Every type must have an explicit decision, including any View All selection.
    """
    strings(returned_types, "returned security-profile types")
    require(isinstance(selections, dict) and set(selections) == set(returned_types),
            "Explicit selections required for every returned profile type; no View All default")
    for selection in selections.values():
        fields(selection, "profileId selectionSource decisionReference isViewAll", "security selection")
        require(text(selection["profileId"]) and selection["selectionSource"] == "explicit"
                and text(selection["decisionReference"]) and type(selection["isViewAll"]) is bool,
                "Security selections require explicit scope decisions")
    return {"status": "handoff_complete", "executionAuthorized": False}


def evaluate_security(context, handoff, evidence_root, *, now=None):
    """Bind explicit selections to the current role mapping and request evidence."""
    fields(context, "schemaVersion runId target requestFingerprint observedAfter rows", "context")
    identity(context, context)
    fields(handoff, "schemaVersion runId target requestFingerprint roleId observedAt "
           "evidenceRefs returnedTypes selections", "security handoff")
    identity(handoff, context)
    require(text(handoff["roleId"]), "Missing resolved roleId")
    current = now or datetime.now(timezone.utc)
    require(timestamp(context["observedAfter"]) <= timestamp(handoff["observedAt"]) <= current,
            "Stale or future security mapping")
    require(handoff["evidenceRefs"], "Security mapping needs evidence")
    verify_evidence(handoff["evidenceRefs"], Path(evidence_root).resolve())
    result = validate_security_selections(handoff["returnedTypes"], handoff["selections"])
    return {**result, "handoffFingerprint": fingerprint(handoff),
            "contextFingerprint": fingerprint(context), "businessReadinessVerified": False}


def load_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "Duplicate JSON property")
            result[key] = value
        return result
    return json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique,
                      parse_constant=lambda _: require(False, "Nonfinite JSON value"))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--context", required=True, help="Independent current assessment context JSON")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--assessment")
    mode.add_argument("--security-handoff", help="Validate explicit profile selections before provider handoff")
    parser.add_argument("--evidence-root", required=True)
    parser.add_argument("--security-bypass-decision", help="Explicit warned user decision for a local data-scope preflight exception only")
    args = parser.parse_args(argv)
    try:
        if args.security_handoff:
            require(not args.security_bypass_decision, "Security assignments cannot use a preflight bypass")
            result = evaluate_security(load_json(args.context), load_json(args.security_handoff), args.evidence_root)
        else:
            result = evaluate(load_json(args.context), load_json(args.assessment), args.evidence_root)
            if args.security_bypass_decision:
                from learning_resources_security_exception import apply_exception
                result = apply_exception(result, load_json(args.context), load_json(args.assessment),
                                         args.evidence_root, load_json(args.security_bypass_decision))
    except (AssessmentError, OSError, ValueError, TypeError, KeyError) as exc:
        # Do not echo source data, file contents or raw OS errors.
        message = str(exc) if isinstance(exc, AssessmentError) else "Unreadable or malformed assessment input"
        print(json.dumps({"status": "invalid", "failureClass": "input_validation",
                          "message": message, "executionAuthorized": False}))
        return 2
    print(json.dumps(result, indent=2))
    return 1 if result.get("blockedRowIds") else 0


if __name__ == "__main__":
    sys.exit(main())
