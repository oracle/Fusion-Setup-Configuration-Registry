"""Local Pulse Survey intake and owner handoff; no Fusion calls or HDL rendering."""
from copy import deepcopy
from datetime import date, time

OWNER = "hcm.hcm-tool.pulse-survey-foundation.pulse-survey-configuration"
PARENT = "hcm.hcm-tool.pulse-survey-foundation"
QUESTIONNAIRE = "survey_questionnaire"
QUESTIONNAIRE_OWNER = "hcm.hcm-tool.questionnaire"
IDENTITY = ("CUSTOM_PULSE_SURVEY_CONFIGURATION", "Pulse Survey Configuration", "HCM Tool", "Pulse Survey Foundation")
GUIDE = "pillars/hcm/hcm-tool/touchpoints-aggregate-data-process/references/pulse-survey-handoff.md"
DOCS = {
    "questionnaire": "https://docs.oracle.com/en/cloud/saas/human-resources/fauat/create-the-questionnaire-for-a-touchpoints-survey.html",
    "journey": "https://docs.oracle.com/en/cloud/saas/human-resources/fauat/create-a-touchpoints-survey-journey.html",
    "settings": "https://docs.oracle.com/en/cloud/saas/human-resources/fauat/configure-the-survey-frequency-and-other-attributes.html",
    "assignment": "https://docs.oracle.com/en/cloud/saas/human-resources/fauat/assign-the-touchpoints-survey.html",
}
FALLBACK_ISSUES = {"unsupported_route", "route_capability", "missing_metadata", "privileges", "owner_failure"}


def verified(record, state, attested):
    return attested(record, state) and bool(record.get("verification_reference"))


def classification_handoff(value, state, attested):
    """Carry verified business values without claiming an HDL field mapping."""
    if not isinstance(value, dict):
        raise ValueError("Survey classification must be an object")
    evidence = value.get("evidence", {})
    if not verified(evidence, state, attested):
        raise ValueError("Survey classification requires current-context verified evidence")
    if not isinstance(evidence.get("catalog_results"), dict):
        raise ValueError("Survey classification requires verified catalog results")
    for field, meaning in (("category", "Survey"), ("subcategory", "Touchpoints")):
        selected = value.get(field, {})
        result = evidence.get("catalog_results", {}).get(field, {})
        if (not isinstance(selected, dict) or selected.get("meaning") != meaning
                or not isinstance(selected.get("code"), str) or not selected["code"].strip()
                or not isinstance(result, dict) or result.get("complete") is not True
                or type(result.get("match_count")) is not int or result["match_count"] != 1
                or result.get("selected") != selected
                or not isinstance(result.get("source_fingerprint"), str)
                or len(result["source_fingerprint"]) != 64
                or any(c not in "0123456789abcdef" for c in result["source_fingerprint"])):
            raise ValueError("Survey " + field + " requires one exact verified catalog match")
    return {"category": deepcopy(value["category"]),
            "subcategory": deepcopy(value["subcategory"]), "evidence": deepcopy(evidence),
            "status": "verified", "business_values_only": True,
            "transport_mapping_owner": OWNER, "require_owner_transport_validation": True,
            "write_authorized": False}


def intake(state, attested):
    """Consume agent-normalized business intent, never classify raw prompt keywords."""
    all_requirements = state.get("task_requirements", {})
    if not isinstance(all_requirements, dict):
        raise ValueError("task_requirements must be an object")
    requirements = deepcopy(all_requirements.get("surveys", {}))
    if not isinstance(requirements, dict):
        raise ValueError("surveys requirements must be an object")
    if "classification" in requirements:
        requirements["classification"] = classification_handoff(
            requirements["classification"], state, attested)
    q = requirements.setdefault("questionnaire", {})
    if not isinstance(q, dict) or q.get("mode") not in (None, "existing", "create"):
        raise ValueError("Survey questionnaire mode must be existing or create")
    if requirements.get("propose_and_use") is True:
        if not requirements.get("delegation_reference"):
            raise ValueError("Survey value delegation requires its user source reference")
        requirements.setdefault("journey_name", "Touchpoints Team Pulse")
        requirements.setdefault("task_name", "Complete Your Team Pulse")
        if q.get("mode") == "create":
            q.setdefault("specification", {
                "name": "Touchpoints Team Pulse Questionnaire", "code": "TOUCHPOINTS_TEAM_PULSE_QNR",
                "subscriber": "Touchpoints", "status": "Active", "scored": True,
                "calculation_rule": "Sum", "section": "Your Work Experience",
                "question": "Overall, how are you feeling about your experience at work this week?",
                "response_type": "Single choice", "question_scored": True,
                "answers": [{"text": text, "score": score} for score, text in enumerate(
                    ("Very negative", "Negative", "Neutral", "Positive", "Very positive"), 1)],
            })
    missing = [key for key in ("journey_name", "task_name") if not requirements.get(key)]
    if q.get("mode") is None:
        missing.append("questionnaire: select existing or create")
    if q.get("mode") == "existing" and not q.get("reference"):
        missing.append("questionnaire.reference")
    prerequisite = None
    if q.get("mode") == "create":
        evidence = q.get("evidence", {})
        resolved = verified(evidence, state, attested)
        confirmed = q.get("disposition") == "already_configured" and attested(evidence, state)
        prerequisite = {
            "key": QUESTIONNAIRE, "name": "Touchpoints Pulse Questionnaire",
            "owner_skill_id": QUESTIONNAIRE_OWNER, "execution_route": "data-loader",
            "catalog_identity": {"task_code": "HRT_MANAGE_QUESTIONNAIRES", "task_name": "Questionnaires",
                                 "offering": "HCM Tool", "functional_area": "Questionnaire"},
            "source_reference": GUIDE, "required_by": ["surveys"],
            "disposition": "completed" if resolved else "already_configured" if confirmed else "configure", "evidence": evidence,
            "missing_inputs": [] if resolved or confirmed or q.get("specification") else ["questionnaire.specification"],
            "requirements": {"requested_operation": "create", "subscriber": "Touchpoints",
                             "specification": q.get("specification", {}),
                             "delegation_reference": requirements.get("delegation_reference"),
                             "parent_skill_id": QUESTIONNAIRE_OWNER,
                             "touchpoints_template_readback": {
                                 "script": "pillars/hcm/hcm-tool/touchpoints-aggregate-data-process/scripts/touchpoints_template_readback.py",
                                 "contract": GUIDE, "method": "GET",
                                 "routing_context": "current target-returned V2 collection self link",
                                 "source_of_target": "core/auth/fusionEnv.properties"},
                             "require_scored_questionnaire_and_questions": True,
                             "resolve_template_and_actual_prerequisites_through_owner": True},
        }
        if resolved:
            q["verified_reference"] = evidence["verification_reference"]
    rollout = requirements.get("rollout", {})
    if not isinstance(rollout, dict):
        raise ValueError("Survey rollout must be an object")
    schedule = rollout.get("schedule", {})
    if not isinstance(schedule, dict):
        raise ValueError("Survey schedule must be an object")
    start, end = schedule.get("start_date"), schedule.get("end_date")
    try:
        start = date.fromisoformat(start) if start else None
        end = date.fromisoformat(end) if end else None
        if schedule.get("local_time"):
            time.fromisoformat(schedule["local_time"])
        weekday = schedule.get("weekday")
        if weekday is not None and (type(weekday) is not int or not 0 <= weekday <= 6):
            raise ValueError("weekday must use Monday=0 through Sunday=6")
        if start and weekday is not None and start.weekday() != weekday:
            raise ValueError("Survey start date does not match the requested weekday")
        if start and end and end < start:
            raise ValueError("Survey end date precedes start date")
    except (ValueError, TypeError) as error:
        raise ValueError(f"Invalid survey schedule: {error}") from error
    requirements.setdefault("journey_status", "Draft")
    requirements["require_owner_preflight"] = True
    requirements["require_exact_questionnaire_resolution"] = True
    requirements["rollout_automation_verified"] = False
    requirements["exact_time_capability_check_required"] = bool(schedule.get("local_time"))
    requirements["rollout_missing_inputs"] = [key for key in (
        "schedule", "audience", "analysis_period", "threshold", "activation")
        if (rollout.get(key) is None if key == "threshold" else not rollout.get(key))]
    if schedule:
        requirements["rollout_missing_inputs"].extend(
            f"schedule.{key}" for key in ("frequency", "start_date") if not schedule.get(key))
        if not schedule.get("end_date") and not schedule.get("occurrences"):
            requirements["rollout_missing_inputs"].append("schedule.end_date or occurrences")
        if schedule.get("frequency") == "weekly" and schedule.get("weekday") is None:
            requirements["rollout_missing_inputs"].append("schedule.weekday")
        if schedule.get("local_time") and not schedule.get("timezone"):
            requirements["rollout_missing_inputs"].append("schedule.timezone")
    return requirements, missing, prerequisite


def fallback(state):
    """Share guidance after an owner failure, never bypass validation or replay a write."""
    outcomes = state.get("task_outcomes", {})
    if not isinstance(outcomes, dict):
        raise ValueError("task_outcomes must be an object")
    failures = []
    for key in (QUESTIONNAIRE, "surveys"):
        outcome = outcomes.get(key, {})
        if not isinstance(outcome, dict) or not isinstance(outcome.get("issue", {}), dict):
            raise ValueError("Invalid survey owner outcome")
        issue = outcome.get("issue", {})
        if issue.get("kind") in FALLBACK_ISSUES:
            failures.append({"key": key, "kind": issue["kind"], "source_reference": issue.get("source_reference")})
    return {"documentation_links": DOCS, "owner_failures": failures,
            "available": bool(failures), "guidance_only": True,
            "reconcile_before_manual_creation": bool(state.get("pending_operation")),
            "preserve_successful_setup": True, "write_authorized": False}
