"""Shared, GET-only Set decisions and accessible choices for Learning Resources."""
from __future__ import annotations

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security


import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import urllib.parse

LEARNING_PROFILE = "ORA_WLF_LEARN_FILTER_BY_SET_MAPPING"
HCM_PROFILE_ALIAS = "ORA_PER_ENABLE_FILTERING_OF_HCM_SETS_BY_USER_SET_MAPPING"
HCM_PROFILE = "ORA_PER_FILTERING_OF_HCM_SETS_BY_USER_SET_MAPPING_ENABLED"
PROFILE_BASE = "/fscmRestApi/resources/11.13.18.05/"
SETS_PATH = "/hcmRestApi/resources/11.13.18.05/hcmSetsLOV"
EVIDENCE_TYPE = "learning_resource_set_assessment"
ASSIGNMENT_PRIVILEGE = "FUN_MANAGE_DATA_ACCESS_FOR_USERS_PRIV"
PROFILE_PRIVILEGE = "FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV"
ASSIGNMENT_GUIDANCE = "learning-resources/reference-data-set-access/README.md"
PROFILE_SKILL = "core.fusion-api.apps-common.profile-options"


class SetAccessBlocked(ValueError):
    """Retain an actionable handoff without authorizing a security write."""
    def __init__(self, recovery):
        self.recovery = recovery
        super().__init__(recovery['message'])


def admin_privilege_status(evidence, privilege, *, target, principal, now=None):
    """Use fresh actor-bound provider evidence; absence of a role is not denial."""
    evidence = evidence or {}
    current = now or datetime.now(timezone.utc)
    try:
        observed = datetime.fromisoformat(evidence['evidenceTimestamp'].replace('Z', '+00:00'))
        valid = (target and principal and principal.get('userName')
                 and principal.get('active') is True
                 and evidence.get('target') == target and evidence.get('principal') == principal
                 and 0 <= (current - observed).total_seconds() <= 3600)
    except (KeyError, TypeError, ValueError, AttributeError):
        valid = False
    if not valid:
        return 'unverified'
    source = evidence.get('privilegeEvidenceSource')
    if (source == 'audit_report' and privilege in evidence.get('requiredPrivileges', [])
            and any(ref.get('type') == 'user_role_access_audit' for ref in evidence.get('evidenceReferences', []))):
        if privilege in evidence.get('grantedPrivileges', []) and privilege in evidence.get('missingPrivileges', []):
            return 'unverified'
        if privilege in evidence.get('grantedPrivileges', []) and evidence.get('outcome') in {'satisfied', 'missing'}:
            return 'satisfied'
        if privilege in evidence.get('missingPrivileges', []) and evidence.get('outcome') == 'missing':
            return 'missing'
    # Oracle 26D delivered-role references, linked in resource-set-filtering.md.
    delivered = {ASSIGNMENT_PRIVILEGE: 'ORA_FND_IT_SECURITY_MANAGER_JOB',
                 PROFILE_PRIVILEGE: 'ORA_FND_APPLICATION_ADMINISTRATOR_JOB'}
    if (evidence.get('outcome') == 'satisfied'
            and source == 'delivered_role'
            and any(ref.get('type') == 'scim_user_roles' for ref in evidence.get('evidenceReferences', []))
            and any(role.get('roleCode') == delivered.get(privilege)
                    for role in evidence.get('assignedRoles', []))):
        return 'satisfied'
    return 'unverified'


def require_accessible_sets(choices, *, target=None, principal=None, privilege_evidence=None):
    """Call only after effective filtering is verified enabled; GET-only recovery."""
    if (choices.get('searchApplied') is True or choices.get('pagingComplete') is not True
            or choices.get('status') not in {'complete', 'empty'}):
        raise ValueError('Set access is unverified; complete the lookup before remediation')
    if choices.get('status') == 'complete' and choices.get('items'):
        return choices
    if choices.get('status') != 'empty' or choices.get('items'):
        raise ValueError('Set lookup status and choices are inconsistent')
    assignment = admin_privilege_status(privilege_evidence, ASSIGNMENT_PRIVILEGE,
                                        target=target, principal=principal)
    profile = admin_privilege_status(privilege_evidence, PROFILE_PRIVILEGE,
                                     target=target, principal=principal)
    next_action = ('assign_user_to_set' if assignment == 'satisfied' else
                   'offer_disable_learning_set_filtering' if assignment == 'missing' else
                   'verify_set_assignment_privilege')
    message = 'Set filtering is enabled, but no accessible Sets were returned for this user. Resource preparation is blocked.'
    prompt = ('Would you like to prepare a Set-access handoff for an authorized security administrator?' if assignment == 'satisfied' else
              'You cannot assign Set access. Would you like to turn off Learning resource Set filtering?' if assignment == 'missing' else
              'Would you like to arrange assignment to a Set? Verify Set-assignment privileges first; if unavailable, offer to turn off Learning resource Set filtering.')
    recovery = {'status': 'blocked', 'failure_class': 'set_access', 'nextAction': next_action,
        'message': message, 'prompt': prompt, 'createAllowed': False, 'mutationAttempted': False,
        'setAccessRecovery': {
            'assignment': {'guidance': ASSIGNMENT_GUIDANCE, 'executionSupported': False,
                'blocker': 'No catalog-backed Set-assignment execution workflow is declared by Learning Resources.',
                'requiredPrivilege': ASSIGNMENT_PRIVILEGE,
                'privilegeStatus': assignment, 'requiresExplicitSetSelection': True, 'requiresApproval': True,
                'missingPrivilegeNextAction': 'offer_disable_learning_set_filtering'},
            'disableFiltering': {'skill': PROFILE_SKILL, 'requiredPrivilege': PROFILE_PRIVILEGE,
                'privilegeStatus': profile, 'profileOptionCode': LEARNING_PROFILE, 'proposedValue': 'N',
                'requiresApproval': True, 'requiresScopeReview': True,
                'nextAction': 'review_profile_change' if profile == 'satisfied' else
                              'ask_profile_administrator' if profile == 'missing' else 'verify_profile_management_privilege'},
            'resume': 'Refresh identity, effective profiles, accessible Sets and dependent prerequisites; regenerate the template/source and obtain a new load preview.'}}
    raise SetAccessBlocked(recovery)


def profile_path(code):
    return PROFILE_BASE + "profileOptions/" + code


def effective_query(code):
    return {"finder": "ProfileOptionNameFinder;ProfileOptionName=" + code,
            "onlyData": "true", "limit": 100, "offset": 0}


def effective_setting(record, code):
    """Resolve these boolean Set profiles; distinguish unset from unreadable.

    A complete successful current-session lookup may contain no value. That
    is disabled for this opt-in feature, not proof of a failed server request.
    Preserve the observed value and default basis separately from the decision.
    """
    if code not in (LEARNING_PROFILE, HCM_PROFILE_ALIAS, HCM_PROFILE):
        raise ValueError("No unset-value default is declared for this profile.")
    definition = record.get("definition", {})
    if (definition.get("httpStatus") != 200 or not isinstance(definition.get("body"), dict)
            or definition["body"].get("ProfileOptionName") != code):
        raise ValueError("Profile definition is unavailable or mismatched: " + code)
    response = record.get("effective", {})
    prefix = "Cannot verify effective Set profile " + code + ": "
    if response.get("httpStatus") != 200:
        status = response.get("httpStatus")
        detail = "HTTP " + str(status) if type(status) is int else "no HTTP result"
        raise ValueError(prefix + "effective lookup returned " + detail + ".")
    body = response.get("body")
    if not isinstance(body, dict):
        raise ValueError(prefix + "expected a JSON object response.")
    items = body.get("items")
    if not isinstance(items, list):
        raise ValueError(prefix + "response has no items array.")
    # Every caller uses the exact-profile finder at offset zero. Count/offset
    # add no evidence when omitted; when supplied they must remain consistent.
    if (body.get("hasMore") is not False
            or "offset" in body and (type(body["offset"]) is not int or body["offset"] != 0)
            or "count" in body and (type(body["count"]) is not int or body["count"] != len(items))):
        raise ValueError(prefix + "effective collection is incomplete or has inconsistent pagination.")
    if not items:
        return {"value": "N", "observedValue": None, "basis": "empty_effective_result"}
    if len(items) != 1 or not isinstance(items[0], dict) or items[0].get("ProfileOptionName") != code:
        raise ValueError(prefix + "expected one matching profile; response is ambiguous or mismatched.")
    if "ProfileOptionValue" not in items[0]:
        raise ValueError(prefix + "matching row omitted ProfileOptionValue.")
    value = items[0]["ProfileOptionValue"]
    if value is None or isinstance(value, str) and not value.strip():
        return {"value": "N", "observedValue": value, "basis": "unset_effective_value"}
    if value not in ("Y", "N"):
        raise ValueError(prefix + "returned value is not Y/N or an explicitly unset value.")
    return {"value": value, "observedValue": value, "basis": "effective_value"}


def effective_value(record, code):
    return effective_setting(record, code)["value"]


def decide(profiles):
    """Recompute applicability from exact definition/effective provider responses."""
    unknown = {"outcome": "unverified", "enabled": None, "omitResourceSet": None,
               "basis": "incomplete_profile_evidence", "profiles": profiles}
    try:
        learning = profiles[LEARNING_PROFILE]
        if learning.get("definition", {}).get("httpStatus") == 404:
            return {"outcome": "satisfied", "enabled": False, "omitResourceSet": True,
                    "basis": "profile_definition_http_404", "profiles": profiles,
                    "message": "Set selection is skipped: the exact Learning profile definition returned HTTP 404, which this workflow treats as disabled."}
        learning_setting = effective_setting(learning, LEARNING_PROFILE)
        learning_value = learning_setting["value"]
        settings = {LEARNING_PROFILE: learning_setting}
        if learning_value == "N":
            return {"outcome": "satisfied", "enabled": False, "omitResourceSet": True,
                    "basis": "learning_profile_disabled", "profiles": profiles,
                    "learningValue": "N", "effectiveValues": settings,
                    "message": "Learning Set filtering is disabled for this session. "
                               + ("The successful lookup returned no effective value; this opt-in profile defaults to N. "
                                  if learning_setting["basis"] != "effective_value" else "")
                               + "Omit resource Set creation fields; preserve existing ownership on updates. "
                                 "The HCM profile does not need to be read when Learning filtering is disabled."}
        alias = profiles[HCM_PROFILE_ALIAS]
        code = HCM_PROFILE if alias.get("definition", {}).get("httpStatus") == 404 else HCM_PROFILE_ALIAS
        settings[code] = effective_setting(profiles[code], code)
        hcm_value = settings[code]["value"]
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        return {**unknown, "message": str(error),
                "nextAction": "Resolve the indicated profile read or response error; a reachable server does not establish the effective value."}
    enabled = learning_value == hcm_value == "Y"
    return {"outcome": "satisfied", "enabled": enabled, "omitResourceSet": not enabled,
            "basis": "combined_effective_profiles", "profiles": profiles,
            "learningValue": learning_value, "hcmValue": hcm_value, "hcmProfile": code,
            "effectiveValues": settings,
            "message": ("Learning resource Set filtering is enabled. Select an accessible Set; ownership cannot be changed after creation."
                        if enabled else "Learning resource Set filtering is disabled. "
                        + ("The successful HCM lookup returned no effective value; this opt-in profile defaults to N. "
                           if settings[code]["basis"] != "effective_value" else "")
                        + "Omit resource Set intake and creation fields; preserve existing ownership on updates.")}


def assess(get):
    """get(path, query=None, allow404=False) returns httpStatus/body evidence."""
    profiles = {}
    for code in (LEARNING_PROFILE, HCM_PROFILE_ALIAS, HCM_PROFILE):
        if code == HCM_PROFILE and profiles[HCM_PROFILE_ALIAS]["definition"].get("httpStatus") != 404:
            break
        definition = get(profile_path(code), allow404=True)
        profiles[code] = {"definition": definition}
        if definition.get("httpStatus") == 200:
            body = definition.get("body")
            if not isinstance(body, dict) or body.get("ProfileOptionName") != code:
                return decide(profiles)
            profiles[code]["effective"] = get(PROFILE_BASE + "profileValues", effective_query(code))
            if code == LEARNING_PROFILE:
                try:
                    if effective_value(profiles[code], code) == "N":
                        return decide(profiles)
                except (ValueError, TypeError, AttributeError):
                    return decide(profiles)
        if code == LEARNING_PROFILE and definition.get("httpStatus") == 404:
            break
    return decide(profiles)


def evidence(decision, *, target, scope, principal, observed_at):
    return {**decision, "evidenceType": EVIDENCE_TYPE, "target": target, "scope": scope,
            "principal": principal, "observedAt": observed_at}


def list_sets(get, *, search=None, max_pages=20):
    """List via the advertised finder; never use an empty search or select a default."""
    if type(max_pages) is not int or max_pages < 1:
        raise ValueError("Invalid Set page bound")
    finder = "findByWord"
    if search is not None:
        if not isinstance(search, str) or not search.strip() or any(c in search for c in ';,\r\n\x00'):
            raise ValueError("Supply a nonblank Set search without finder separators")
        finder += ";FilterAttributes=SetCode SetName,SearchTerms=" + search.strip()
    description = get(SETS_PATH + "/describe")
    if description.get("httpStatus") != 200:
        raise ValueError("Set lookup metadata is unavailable")
    resource = description.get("body", {}).get("Resources", {}).get("hcmSetsLOV", {})
    finders = resource.get("collection", {}).get("finders", resource.get("finders", []))
    if not isinstance(finders, list) or not any(isinstance(f, dict) and f.get("name") == "findByWord" for f in finders):
        raise ValueError("Set lookup does not advertise findByWord")
    rows, seen, offset = [], set(), 0
    for _ in range(max_pages):
        response = get(SETS_PATH, {"finder": finder, "onlyData": "true", "limit": 100,
                       "offset": offset, "fields": "SetId,SetCode,SetName,Description"})
        body = response.get("body", {})
        items = body.get("items")
        if (response.get("httpStatus") != 200 or not isinstance(items, list)
                or type(body.get("hasMore")) is not bool or type(body.get("count")) is not int
                or body["count"] != len(items) or type(body.get("offset")) is not int or body["offset"] != offset):
            raise ValueError("Set collection read failed or pagination is incomplete")
        for item in items:
            if (not isinstance(item, dict) or not str(item.get("SetId", "")).isdigit()
                    or not item.get("SetCode") or not item.get("SetName") or str(item["SetId"]) in seen):
                raise ValueError("Set identity is missing or repeated")
            seen.add(str(item["SetId"]))
            rows.append({key: item.get(key) for key in ("SetId", "SetCode", "SetName", "Description")})
        if not body["hasMore"]:
            return {"status": "complete" if rows else "empty", "pagingComplete": True,
                    "count": len(rows), "items": rows, "searchApplied": search is not None,
                    "message": "Choose an accessible Set." if rows else
                    "No accessible Sets were returned for this account/query. Verify active user-to-Set mappings; this is not proof that no Sets exist."}
        if not items:
            raise ValueError("Set pagination did not advance")
        offset += len(items)
    raise ValueError("Set pagination bound reached; choices are incomplete")


def selected_set(choices, set_id):
    if choices.get("pagingComplete") is not True or choices.get("status") != "complete" or set_id is None:
        raise ValueError("An explicit accessible Set is required")
    matches = [item for item in choices["items"] if str(item["SetId"]) == str(set_id)]
    if len(matches) != 1:
        raise ValueError("Selected Set is inaccessible or ambiguous")
    return matches[0]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--properties", required=True, type=Path)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--list-sets", action="store_true")
    parser.add_argument("--search")
    args = parser.parse_args(argv)
    root = next(p for p in Path(__file__).resolve().parents if (p / "core").is_dir())
    sys.path.insert(0, str(root / "core/data-loader/scripts"))
    import data_loader_metadata as metadata
    import learning_resources_transport as transport
    config = learning_security.checked_config(metadata.read_config(args.properties, token_cache="auto", open_browser=False, callback_timeout=15))
    if config["host"].rstrip("/") != args.target.rstrip("/") or config["environment"] != args.environment:
        raise ValueError("Selected Set lookup target differs from configured environment")
    def get(path, query=None, allow404=False):
        url = config["host"] + path + ("?" + urllib.parse.urlencode(query) if query else "")
        try:
            return {"httpStatus": 200, "body": transport.get_json(url, config["auth"], stage="learning-resource-set-read")}
        except metadata.DataLoadError as error:
            if allow404 and error.http_status == 404:
                return {"httpStatus": 404, "body": None}
            raise
    try:
        result = assess(get)
    except metadata.DataLoadError as error:
        result = {'outcome': 'unverified', 'enabled': None, 'omitResourceSet': None,
                  'httpStatus': error.http_status, 'message': 'Fusion authentication or profile read failed; no disabled default.',
                  'nextAction': 'Verify the enrolled login and profile read access before retrying.'}
    result.update(target=config["host"], environment=args.environment, observedAt=datetime.now(timezone.utc).isoformat(), mutationAttempted=False)
    if args.list_sets or args.search is not None:
        try:
            result["sets"] = list_sets(get, search=args.search) if result["enabled"] is True else {"status": "not_requested", "items": []}
        except (metadata.DataLoadError, ValueError) as error:
            result['sets'] = {'status': 'unverified', 'items': [], 'message':
                str(error) if isinstance(error, ValueError) else 'Set REST read failed; verify login, access and transport.'}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "profiles"}, indent=2))
    return 0 if result["outcome"] == "satisfied" and result.get("sets", {}).get("status") != "unverified" else 1


if __name__ == "__main__":
    raise SystemExit(main())
