"""Conditional CAP create Set policy. Pure evaluation; injected GETs only.

Reuse the Learning Resources profile/LOV parser, without its resource-specific
HTTP-404 compatibility exemption. A missing CAP profile is unverified.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
import importlib.util
from pathlib import Path
import re

_path = Path(__file__).resolve().parents[3] / "learning-resources/scripts/learning_resource_sets.py"
_spec = importlib.util.spec_from_file_location("cap_resource_sets", _path)
SETS = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SETS)
SOURCE = "create-source-contract.md#conditional-set-ownership"
MAX_AGE_SECONDS = 1800


def require(condition, message):
    if not condition:
        raise ValueError("CAP Set: " + message)


def set_id(value):
    """Preserve decimal identity without float conversion or coercing booleans."""
    require(type(value) in (str, int) and re.fullmatch(r"0|[1-9][0-9]{0,17}", str(value)),
            "setId must be an exact nonnegative decimal identifier of at most 18 digits")
    return str(value)


def _explicit_value(record, code):
    """CAP requires an observed Y/N; another skill's unset default is not evidence."""
    try:
        setting = SETS.effective_setting(record, code)
        if setting["basis"] != "effective_value":
            raise ValueError("An explicit effective Y/N value is required for " + code)
        return setting["value"]
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise ValueError("CAP Set: effective Set filtering is unverified; "
                         "read both effective profiles through Core") from exc


def decision(profiles):
    """Validate both CAP observations, including when Learning filtering is off."""
    try:
        learning = _explicit_value(profiles[SETS.LEARNING_PROFILE], SETS.LEARNING_PROFILE)
        alias = profiles[SETS.HCM_PROFILE_ALIAS]
        code = (SETS.HCM_PROFILE if alias.get("definition", {}).get("httpStatus") == 404
                else SETS.HCM_PROFILE_ALIAS)
        hcm = _explicit_value(profiles[code], code)
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise ValueError("CAP Set: effective Set filtering is unverified; "
                         "read both effective profiles through Core") from exc
    enabled = learning == hcm == "Y"
    return {"outcome": "satisfied", "enabled": enabled, "omitResourceSet": not enabled,
            "basis": "combined_effective_profiles", "profiles": profiles,
            "learningValue": learning, "hcmValue": hcm, "hcmProfile": code}


def observe(get, *, environment, fingerprint, now=None):
    """Return preparation evidence; never default unavailable profiles to disabled."""
    def read_profile(code):
        definition = get(SETS.profile_path(code), allow404=True)
        record = {"definition": definition}
        if (isinstance(definition, dict) and definition.get("httpStatus") == 200
                and isinstance(definition.get("body"), dict)
                and definition["body"].get("ProfileOptionName") == code):
            record["effective"] = get(SETS.PROFILE_BASE + "profileValues", SETS.effective_query(code))
        return record

    profiles = {SETS.LEARNING_PROFILE: read_profile(SETS.LEARNING_PROFILE)}
    _explicit_value(profiles[SETS.LEARNING_PROFILE], SETS.LEARNING_PROFILE)
    profiles[SETS.HCM_PROFILE_ALIAS] = read_profile(SETS.HCM_PROFILE_ALIAS)
    definition = profiles[SETS.HCM_PROFILE_ALIAS]["definition"]
    if isinstance(definition, dict) and definition.get("httpStatus") == 404:
        profiles[SETS.HCM_PROFILE] = read_profile(SETS.HCM_PROFILE)
    result = decision(profiles)
    check = {"status": "verified", "source": SOURCE,
             "environment": deepcopy(environment), "sourceFingerprint": fingerprint,
             "verifiedAt": (now or datetime.now(timezone.utc)).isoformat(),
             "profiles": profiles}
    if result["enabled"]:
        check["accessibleSets"] = SETS.list_sets(get)
    return check


def filtering(evidence, *, now=None):
    check = evidence.get("checks", {}).get("setFiltering", {})
    require(isinstance(check, dict) and check.get("status") == "verified"
            and isinstance(check.get("source"), str) and bool(check["source"].strip()),
            "current effective profile evidence is required for setId")
    require(check.get("environment") == evidence.get("environment")
            and check.get("sourceFingerprint") == evidence.get("sourceFingerprint"),
            "Set evidence target or source changed; refresh preparation")
    try:
        observed = datetime.fromisoformat(check["verifiedAt"].replace("Z", "+00:00"))
        age = ((now or datetime.now(timezone.utc)) - observed).total_seconds()
    except (KeyError, ValueError, TypeError, AttributeError) as exc:
        raise ValueError("CAP Set: valid observation timestamp is required") from exc
    require(0 <= age <= MAX_AGE_SECONDS, "Set evidence expired or future-dated; refresh preparation")
    return decision(check.get("profiles", {}))


def policy(evidence, *, now=None):
    """Return the permitted create mode, retaining raw metadata required markers."""
    fields = evidence.get("fields", {})
    rules = evidence.get("checks", {}).get("defaultsAndDates", {}).get("omissionRules", {})
    intended = evidence.get("intendedFields", {})
    if ("setId" not in fields and "setId" not in intended and "setId" not in rules
            and "setFiltering" not in evidence.get("checks", {})):
        return {"mode": "legacy", "expectedSetId": None}
    enabled = filtering(evidence, now=now)["enabled"]
    field = fields.get("setId", {})
    require(field.get("type") in {"string", "integer", "number"}
            and type(field.get("required")) is bool,
            "current setId metadata is missing or contradictory")
    if not enabled:
        require("setId" not in intended, "filtering is disabled; omit setId from the reviewed source")
        rule = rules.get("setId", {})
        require(rule.get("handling") == "server-defaulted" and rule.get("expectedValue") == "0"
                and isinstance(rule.get("source"), str) and bool(rule["source"].strip())
                and rule.get("knownContradiction") is False and rule.get("readbackRequired") is True,
                "disabled filtering requires attributed default 0 and Set readback")
        return {"mode": "server-default", "expectedSetId": "0"}
    require("setId" not in rules, "enabled filtering cannot use a server-default omission")
    require("setId" in evidence.get("templateFields", []) and field.get("createAllowed") is True
            and field.get("loaderMappingVerified") is True,
            "filtering is enabled but Data Loader has no create mapping for setId; reconcile the registration/template")
    selected = set_id(intended.get("setId"))
    require(isinstance(intended.get("setId"), str), "keep the selected setId as text in Data Loader input")
    choices = evidence["checks"]["setFiltering"].get("accessibleSets", {})
    SETS.selected_set(choices, selected)
    for key in ("maxLength", "precision"):
        limit = field.get(key)
        if limit is not None:
            require(type(limit) is int and limit > 0 and len(selected) <= limit,
                    "selected setId exceeds current metadata " + key)
    return {"mode": "selected", "expectedSetId": selected}


def apply(evidence, observation, *, selected_id=None, now=None):
    """Attach observed policy to a copy; this does not verify other create checks."""
    result = deepcopy(evidence)
    result.setdefault("checks", {})["setFiltering"] = deepcopy(observation)
    enabled = filtering(result, now=now)["enabled"]
    rules = result["checks"].setdefault("defaultsAndDates", {}).setdefault("omissionRules", {})
    if enabled:
        require(selected_id is not None, "select one of the accessible Sets before preparing creation")
        require("setId" not in result["intendedFields"]
                or result["intendedFields"]["setId"] == set_id(selected_id),
                "selected Set conflicts with the reviewed input")
        result["intendedFields"]["setId"] = set_id(selected_id)
        rules.pop("setId", None)
    else:
        require(selected_id is None, "filtering is disabled; a Set must not be supplied")
        rules.setdefault("setId", {"handling": "server-defaulted", "expectedValue": "0", "source": SOURCE,
                                   "knownContradiction": False, "readbackRequired": True})
    policy(result, now=now)
    return result


def verify_readback(expectation, root):
    require(isinstance(expectation, dict) and expectation.get("mode") in {"server-default", "selected"},
            "frozen creation Set expectation is required")
    expected = set_id(expectation.get("expectedSetId"))
    require(expectation["mode"] != "server-default" or expected == "0", "invalid default Set expectation")
    require(set_id(root.get("setId")) == expected, "created Set differs from the approved creation policy")
    return {"status": "verified", "setId": expected}
