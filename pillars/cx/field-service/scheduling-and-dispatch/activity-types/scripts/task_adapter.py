"""Activity Types adapter for the shared Field Service workflow."""
from __future__ import annotations
import importlib.util, sys
from copy import deepcopy
from pathlib import Path
from typing import Any
from urllib.parse import quote
ROOT=Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "scripts"))
from task_orchestration import WorkflowBlocked, resolve_execution_route
def _load(name: str) -> Any:
    spec=importlib.util.spec_from_file_location(name,ROOT/f"{name}.py"); module=importlib.util.module_from_spec(spec); assert spec and spec.loader; spec.loader.exec_module(module); return module
PAYLOADS=_load("build_activity_types_preview"); PREVIEWS=_load("build_activity_types_execution_preview")


def _active_english_is_available(languages: object) -> bool:
    """Check the OFSC metadata language collection for an active English locale."""
    if not isinstance(languages, dict):
        return False
    items = languages.get("items")
    if not isinstance(items, list):
        return False
    return any(
        isinstance(item, dict)
        and isinstance(item.get("label"), str)
        and (item["label"].casefold() == "en" or item["label"].casefold().startswith("en-"))
        and item.get("active") in (True, "true", "TRUE")
        for item in items
    )


def _preserve_existing_optional_fields(body: dict[str, Any], baseline: dict[str, Any]) -> None:
    """Default-disabled features apply to creates, not implicit resets on PUT."""
    if "features" in body:
        features = baseline.get("features")
        if (not isinstance(features, dict) or not set(body["features"]) <= set(features)
                or set(features) - set(body["features"]) - {"warehouseVisit"}
                or any(type(value) is not bool for value in features.values())):
            raise RuntimeError("Existing Activity Type feature state is incomplete or unmapped; refusing to infer replacement values.")
        body["features"] = {key: deepcopy(features[key]) for key in body["features"]}
        if features.get("warehouseVisit") and body.get("groupLabel") != baseline.get("groupLabel"):
            raise RuntimeError("Warehouse Visit activity types cannot change group.")
    for field in ("colors", "timeSlots", "segmentMinDuration", "segmentMaxDuration"):
        if field in baseline and baseline[field] is not None:
            body[field] = deepcopy(baseline[field])
    if "translations" in body:
        existing = baseline.get("translations")
        if not isinstance(existing, list) or any(
                not isinstance(item, dict) or not isinstance(item.get("language"), str)
                or not isinstance(item.get("name"), str) for item in existing):
            raise RuntimeError("Existing Activity Type translations are incomplete; refusing to replace them.")
        replacements = {item["language"]: item for item in body["translations"]}
        # GET includes read-only languageISO metadata; PUT accepts language/name.
        body["translations"] = [deepcopy(replacements.pop(item["language"], {key: item[key] for key in ("language", "name")})) for item in existing]
        body["translations"].extend(deepcopy(list(replacements.values())))


def _design_issues(requests: list[dict[str, Any]]) -> list[dict[str, str]]:
    """Review mapped intent without treating configuration as business evidence.

    Messages are static: workbook values, labels and narrative text must not
    enter the shared runner's durable design-review diagnostics.
    """
    issues: dict[str, dict[str, str]] = {}

    def record(rule: str, message: str, *, error: bool = False) -> None:
        if rule in issues and issues[rule]["severity"] == "Error":
            return
        issues[rule] = {
            "ruleId": rule, "severity": "Error" if error else "Warning",
            "blockingCondition": message,
            "recommendation": ("Resolve the contradictory Activity Type settings before preview."
                               if error else "Review the applicable business design with the implementation owner; metadata checks alone do not establish readiness."),
        }

    feature_rules = {
        "AT.DURATION_LEARNING": ("calculateActivityDurationUsingStatistics",),
        "AT.SEGMENTATION": ("isSegmentingEnabled",),
        "AT.TIME_SLOTS": ("supportOfTimeSlots",),
        "AT.ROUTING_CAPABILITIES": ("allowCreationInBuckets", "allowMoveBetweenResources", "calculateTravel", "allowToCreateFromIncomingInterface", "allowToSearch", "supportOfLinks"),
        "AT.SKILL_AND_ZONE_ELIGIBILITY": ("supportOfWorkSkills", "supportOfWorkZones", "supportOfPreferredResources"),
        "AT.INVENTORY_ROUTING": ("supportOfInventory", "supportOfRequiredInventory"),
        "AT.NOTIFICATIONS_AND_TIME_ZONE": ("enableDayBeforeTrigger", "enableReminderAndChangeTriggers", "enableNotStartedTrigger", "enableSwWarningTrigger", "calculateDeliveryWindow", "slaAndServiceWindowUseCustomerTimeZone"),
        "AT.PRIVACY_AND_PRESENTATION": ("disableLocationTracking",),
        "AT.INTERNAL_ACTIVITY_PATTERNS": ("allowMassActivities", "allowRepeatingActivities", "isTeamworkAvailable"),
    }
    for request in requests:
        body = request["body"]
        features = body.get("features", {})
        # Workbook intake validates the required manual-duration baseline.
        # As with sibling skills, warn only for an applicable unresolved rule;
        # passing these checks is not business sign-off or readiness proof.
        if body.get("groupLabel") not in {"customer", "internal", "teamwork", "task"}:
            record("AT.GROUP_STRATEGY", "A custom group's business need and suitability require review; exact group identity is checked separately during preflight.")
        for rule, keys in feature_rules.items():
            if any(features.get(key) is True for key in keys):
                record(rule, "The applicable enabled capability requires operating-model evidence beyond its API setting.")
        if body.get("timeSlots"):
            record("AT.TIME_SLOTS", "Slot eligibility, duration and overlap suitability require business review.")
        if body.get("colors"):
            record("AT.PRIVACY_AND_PRESENTATION", "The existing color convention requires business review; preserving it does not validate its meaning.")
        if any(value is True for value in features.values()) or body.get("colors") or body.get("timeSlots"):
            record("AT.OPTIONAL_FEATURES", "Optional settings require documented business decisions; unchanged baseline settings are preserved, not certified.")
        if features.get("isSegmentingEnabled") is True and features.get("calculateActivityDurationUsingStatistics") is True:
            record("AT.SEGMENTATION", "Segmentation and statistical duration cannot both be enabled.", error=True)
        if features.get("supportOfRequiredInventory") is True and features.get("supportOfInventory") is False:
            record("AT.INVENTORY_ROUTING", "Required inventory cannot be enabled while inventory support is disabled.", error=True)
    return list(issues.values())


class ActivityTypesAdapter:
    task_code="ORA_FFS_TS_ACTIVITY_TYPES"
    def resolve_route(self,direction: str|None)->dict[str,str]: return resolve_execution_route(ROOT.parent/"ora-resource"/"ora_rest_execution.md",self.task_code,direction)
    def validate_design(self, workbook: Path) -> list[dict[str, str]]:
        return _design_issues(PAYLOADS.build_preview_data(workbook)["requests"])

    def preflight(self,workbook: Path,get: Any,temp: Path)->tuple[dict[str,Any],dict[str,dict[str,Any]]]:
        # Validate every record before reading metadata. Each candidate group
        # must resolve by its exact stable label; never force Customer.
        payload=PAYLOADS.build_preview_data(workbook)
        languages=get("/api/field-service/configuration/v1/languages",temp/"languages.json")
        if not _active_english_is_available(languages): raise RuntimeError("Target environment does not expose an active English language.")
        groups = dict.fromkeys(request["body"]["groupLabel"] for request in payload["requests"])
        for sequence, label in enumerate(groups, 1):
            group=get(f"/api/field-service/configuration/v1/activityTypeGroups/{quote(label, safe='')}",temp/f"group-{sequence}.json")
            if not isinstance(group, dict) or group.get("label") != label:
                raise RuntimeError("Selected Activity Type Group could not be verified by its exact stable label; provide a Group Label rather than an unresolved display name.")
        baselines={}
        for sequence,request in enumerate(payload["requests"],1):
            label=request["body"]["label"]
            baseline=get(request["path"],temp/f"baseline-{sequence}.json")
            if baseline is None:
                baselines[label]={"label":label,"state":"not_found"}
            else:
                _preserve_existing_optional_fields(request["body"], baseline)
                baselines[label]=baseline
            overrides = request.pop("featureOverrides", {})
            if overrides:
                request["body"].setdefault("features", {}).update(overrides)
        # Also inspect the final replacement: a preserved feature can conflict
        # with an explicit selection even when the create candidate was valid.
        if any(issue["severity"] == "Error" for issue in _design_issues(payload["requests"])):
            raise WorkflowBlocked("Activity Types final payload contains contradictory design settings.")
        payload["capabilityPolicy"]="new records default disabled; existing optional settings preserved"
        planned = payload["requests"]
        payload["requests"] = [request for request in planned if baselines[request["body"]["label"]].get("state") == "not_found" or self.mismatches(request["body"], baselines[request["body"]["label"]])]
        payload["unchangedCount"] = len(planned) - len(payload["requests"])
        return payload,baselines
    def build_preview(self,payload: dict[str,Any],environment: str,baselines: dict[str,dict[str,Any]])->dict[str,Any]:
        # Include review of preserved baseline settings as well as authored
        # intent. Do not alter the request or current-state baseline.
        issues = _design_issues(payload["requests"])
        payload["designValidation"] = {"status": "review_required" if issues else "passed", "issues": issues}
        return PREVIEWS.build_execution_preview(payload,"ora_rest_execution",environment,baselines)
    def mismatches(self,expected: dict[str,Any],actual: dict[str,Any])->list[str]:
        result=[key for key in ("label","active","groupLabel","defaultDuration") if actual.get(key)!=expected.get(key)]
        if [{k:x.get(k) for k in ("language","name")} for x in actual.get("translations",[])]!=expected.get("translations"): result.append("translations")
        result.extend(key for key in ("colors", "timeSlots", "segmentMinDuration", "segmentMaxDuration") if key in expected and actual.get(key) != expected[key])
        return result+[f"features.{k}" for k,v in expected.get("features",{}).items() if actual.get("features",{}).get(k)!=v]

    def verify(self, request: dict[str, Any], actual: dict[str, Any]) -> list[str]:
        differences = self.mismatches(request["body"], actual)
        derived = request.get("baseline", {}).get("features", {}).get("warehouseVisit")
        if derived is not None and actual.get("features", {}).get("warehouseVisit") != derived:
            differences.append("features.warehouseVisit")
        return differences
