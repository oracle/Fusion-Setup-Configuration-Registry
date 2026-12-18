"""Derive Course checker input from retained intent and attributed foundations."""
from copy import deepcopy
import importlib.util
from pathlib import Path

import course_association_contract as association
import course_activation_contract as activation
import course_combined_create as combined
import course_parent_create as parent_only
import course_field_update as field_update

_spec = importlib.util.spec_from_file_location("_course_final_checker",
    Path(__file__).resolve().parents[1] / "manage-courses/scripts/validate_course_contract.py")
checker = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(checker)


def checker_input(request, facts, now=None):
    if request.get('dff_values'):
        raise ValueError('CRS-DFF-ENCODING: qualify registered child serialization before preparing DFF bytes')
    value = {"environment": request["environment"], "artifactRef": request.get("artifact_sha256"), "rows": []}
    if field_update.applies(request):
        value.update(field_update.checker_input(request, facts.get("field_update_snapshot"), now))
    elif parent_only.applies(request):
        fact = facts.get("parent_identity_recovery")
        assessed = parent_only.assess(request, fact, now)
        if assessed["status"] != "satisfied":
            raise ValueError(assessed["reason"])
        parent = parent_only.proposed(request)
        description = {k: v for k, v in parent.items() if k in (checker.SHORT, checker.LONG)}
        value.update(loaderContract=parent_only.checker_contract(request, fact),
            rows=[{"rowId": request["row_id"], "payload": parent, "descriptionIntent": description}],
            instructorDelta=fact.get('instructor_delta'))
    elif combined.applies(request):
        fact = facts.get("association_execution")
        assessed = combined.assess(request, fact, facts.get("child_eligibility"), now)
        if assessed["status"] != "satisfied":
            raise ValueError(assessed["reason"])
        parent, activities = combined.proposed(request)
        description = {k: v for k, v in parent.items() if k in (checker.SHORT, checker.LONG)}
        value.update(mode=combined.MODE, importKey=parent[combined.KEY],
            loaderContract=combined.checker_contract(request, fact),
            rows=[{"rowId": request["row_id"], "payload": parent, "descriptionIntent": description}],
            activityRows=[{"rowId": request["row_id"] + "-activity-" + str(i + 1), "payload": row}
                          for i, row in enumerate(activities)])
    elif activation.applies(request):
        fact = facts.get("activation_snapshot")
        assessed = activation.assess(request, fact, facts.get("content_readiness"), facts.get("assignment_impact"), now)
        if assessed["status"] != "satisfied":
            raise ValueError(assessed["reason"])
        contract = fact.get("loaderContract", {})
        if contract.get("evidenceRef") != "course_activation_contract.collect_mapping":
            raise ValueError("Current activation loader mapping is required")
        dates = [v for v in (request.get("inputs", {}).get("effectiveDateIntent"),
                            request.get("effective_date_intent"), request.get("effectiveDateIntent")) if v is not None]
        dates = ["current" if v == "today" else v for v in dates]
        if dates and any(v != dates[0] for v in dates):
            raise ValueError("Conflicting Course effective-date intent")
        date = dates[0] if dates else "current"
        instruction, _ = checker.effective_instruction(date)
        value.update(loaderContract=deepcopy(contract), rows=[{"rowId": request["row_id"],
            "effectiveDateIntent": date, "payload": {"learningItemNumber": activation.target(request),
                "learningItemStatus": "ORA_ACTIVE", "RestAction": "PATCH", "effectiveOf": instruction}}])
    else:
        fact = facts.get("association_execution")
        assessed = association.assess(request, fact, facts.get("child_eligibility"), now)
        if assessed["status"] != "satisfied":
            raise ValueError(assessed["reason"])
        rows = association.proposed_rows(request)
        value.update(mode="association", courseNumber=rows[0]["learningItemNumber"],
            loaderContract=association.checker_contract(request, fact),
            activityRows=[{"rowId": "activity-" + str(i + 1), "payload": row} for i, row in enumerate(rows)])
    return value


def validate_final(request, facts, content, now=None):
    if content is None:
        return ["Exact final Course DAT/ZIP bytes are required"]
    try:
        result = checker.validate_artifact(checker_input(request, facts, now), content, now=now)
        if result["status"] != checker.ELIGIBLE:
            return result["issues"] + [issue for row in result["rows"] for issue in row["issues"]]
        return []
    except (ValueError, KeyError, TypeError, AttributeError):
        return ["Course mapping, current state or exact proposal is incomplete"]
