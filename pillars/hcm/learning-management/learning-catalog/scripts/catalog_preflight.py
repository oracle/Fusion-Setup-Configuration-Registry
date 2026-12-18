"""Read-only Learning Catalog readiness assessment; never an executor.

Input adapters normalize task intent; task-owned contracts define applicability.
Evidence files are audit artifacts, not bearer capabilities: the workflow must
obtain them from the named provider, never accept a customer's verified flag.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import re

from catalog_access_audit import audit_check
from catalog_access import (AREA, binding, contract, assess_access, assess_scope,
                            result, validate_envelope, fingerprint)
from community_dff_assessment import assess as assess_dff
import learning_path_section_delete as path_section_delete
import learning_path_section_add as path_section_add
import self_paced_text_fields as text_fields
import self_paced_content_contract as content_contract
import self_paced_state as spl_state
import event_activity_contract as event_contract
import course_child_eligibility as course_children
import course_association_contract as course_association
import course_combined_create as course_combined
import course_parent_create as course_parent
import course_field_update as course_fields
import course_private_cap as private_cap
import course_activation_contract as course_activation
import course_copy_contract as course_copy
import learning_path_activity_resolver as path_activities
import learning_path_duplicate_check as path_duplicates


def requirements(task):
    contract(task)
    return json.loads((AREA / task / "references/foundation-contract.json").read_text(encoding="utf-8"))


def applies(rule, request):
    trigger = rule["when"]
    if trigger == "learning_path_evaluation":
        from learning_path_evaluation import requested
        return requested(request)
    if trigger == 'uploaded_completion_policy':
        return (request.get('task') == 'manage-self-paced-learning'
                and request.get('operation') == 'create'
                and str(request.get('inputs', {}).get('content_format_intent',
                        request.get('inputs', {}).get('content_format', ''))).upper() in
                ('CMI5', 'SCORM 1.2', 'SCORM 2004'))
    if course_copy.applies(request) and rule['id'] in (
            'copy_snapshot', 'field_update_snapshot', 'private_cap_preservation',
            'parent_identity_recovery', 'assignment_impact', 'cap_readiness', 'course_dates'):
        return rule['id'] == 'copy_snapshot'  # Copy owns its exact action, CAP and impact snapshot.
    if request.get('task') == 'manage-learning-paths' and rule['id'] == 'learner_audience':
        # Visibility alone never requires audiences. Supplied selections (even
        # malformed ones) must still be validated despite false scope hints.
        return request.get('audience_intent') not in (None, [])
    if request.get('task') == 'manage-events' and request.get('operation') != 'read':
        event = request.get('inputs', {}).get('event', {})
        if rule['id'] == 'learner_audience' and (event.get('learningItemVisibility') == 'PRIVATE'
                                                or request.get('audience_intent') is not None):
            return True
        if rule['id'] == 'other_references':
            parent_fields = {'activities', 'learningItemNumber', 'learningItemTitle', 'learningItemType',
                'learningItemVisibility', 'learningItemStatus', 'learningItemCatalogProfileNumber',
                'learningItemDescription', 'learningItemLongDescription', 'eventCapacityEnabled',
                'eventCapacityMinimum', 'eventCapacityMaximum', 'eventWaitlistEnabled',
                'eventWaitlistMaximum', 'eventWaitlistMaximumEnabled', 'eventClassroomNumber', 'eventTrainingSupplierNumber',
                'eventWaitlistCutoffDays', 'eventWaitlistSeatAcceptanceEnabled', 'eventWaitlistRule'}
            activity_fields = {'title', 'activityType', 'startDate', 'endDate', 'timezone',
                               'classrooms', 'virtualClassroomURL', 'instructors'}
            from event_provider_contract import FIELDS as provider_fields
            activity_fields |= provider_fields
            from event_activity_policies import FIELDS as activity_policy_fields
            activity_fields |= activity_policy_fields
            if request.get('operation') == 'update':
                from event_update import FIELDS
                parent_fields |= FIELDS
            if set(event) - parent_fields or any(set(row) - activity_fields
                    for row in event.get('activities', []) if isinstance(row, dict)):
                return True  # Explicit extra enrollment/access/reference fields need their owner.
    if request.get('task') == 'manage-events' and rule['id'] == 'schedule_resources':
        from event_provider_contract import applies as provider_applies
        from event_delivery import applies as delivery_applies
        if provider_applies(request) or delivery_applies(request):
            return True
        event = request.get('inputs', {}).get('event', {})
        if event.get('learningItemType') == 'ORA_IN_PERSON' or any(
                any(k in row for k in ('classrooms', 'instructors', 'trainingSupplierNumber'))
                for row in event.get('activities', []) if isinstance(row, dict)):
            return True
    if (rule['id'] == 'content_readiness' and request.get('task') == 'manage-self-paced-learning'
            and request.get('operation') == 'create' and spl_state.content.binary_applies(request)):
        # A new uploaded-file child cannot have persisted usability before import.
        # Child eligibility validates the proposed content; readback follows the load.
        return False
    if spl_state.applies(request):
        supplied = request.get('inputs') if isinstance(request.get('inputs'), dict) else {}
        if rule['id'] == 'learner_audience' and request.get('audience_intent') is not None:
            return True
        if rule['id'] == 'person_data_scope' and any(isinstance(row, dict) and row.get('type') == 'Person'
                                                    for row in request.get('audience_intent', []) or []):
            return True
        if rule['id'] == 'language' and request.get('intake_reference_version') == 1 and ('learningItemSupportedLanguages' in supplied
                or 'learningItemSupportedLanguages' in request.get('reference_intents', {})):
            return True
        if rule['id'] == 'self_paced_snapshot':
            return True
        if rule['id'] in ('content_readiness', 'assignment_impact', 'lifecycle') and request.get('operation') != 'create':
            return True
        if rule['id'] == 'person_data_scope' and any(k.endswith('PersonNumber') for k in supplied):
            return True
        if rule['id'] == 'child_eligibility' and request.get('operation') == 'create':
            return True
        if rule['id'] == 'binary_content' and content_contract.binary_applies(request):
            return True
    if (request.get("task") == "manage-learning-paths"
            and request.get("operation") == "activate"
            and rule["id"] in ("lifecycle", "path_graph", "content_readiness", "assignment_impact")):
        return True
    if rule["id"] == "child_eligibility" and request.get("task") == "manage-learning-paths":
        return path_activities.applies(request)
    if rule["id"] == "child_eligibility" and event_contract.applies(request):
        return True
    if request.get("task") == "manage-courses":
        import course_fields as course_values
        supplied = request.get('inputs') if isinstance(request.get('inputs'), dict) else {}
        if rule['id'] == 'learner_audience' and private_cap.audience_intent(request):
            return True
        if (rule['id'] == 'learner_audience' and request.get('operation') == 'create'
                and supplied.get('learningItemVisibility') == 'PRIVATE'):
            # Private visibility is a parent field, not an audience association.
            # Explicit audience intent above remains blocked even with false hints.
            return False
        if rule['id'] == 'private_cap_preservation':
            return course_fields.applies(request)
        if rule['id'] == 'person_data_scope' and any(k.endswith('PersonNumber') for k in supplied):
            return True
        if rule['id'] == 'other_references' and (course_values.REFERENCES & supplied.keys() or course_values.INTENT in supplied):
            return True
        if rule["id"] == "field_update_snapshot":
            return course_fields.applies(request)
        if course_fields.applies(request) and rule["id"] in ("assignment_impact", "course_dates", "cap_readiness"):
            return True
        if rule["id"] == "parent_identity_recovery":
            return course_parent.applies(request)
        if course_activation.applies(request):
            if rule['id'] in ('content_readiness', 'assignment_impact'):
                return False  # Status-only PATCH; readiness is a disclosed observation.
            if rule['id'] in ('activation_snapshot', 'lifecycle', 'course_dates'):
                return True
        if rule["id"] == "child_eligibility":
            return course_children.applies(request)
        if rule["id"] == "association_execution":
            return course_children.association_requested(request)
        if rule["id"] == "course_dates" and course_children.association_requested(request):
            return False  # No parent PATCH in the explicit child-only contract.
    if rule["id"] in ("child_eligibility", "content_readiness") and content_contract.applies(request):
        return True
    if rule["id"] == "self_paced_text_fields":
        return text_fields.applies(request)
    if rule["id"] == "loader_registration" and request.get("execution_route") == "direct_rest":
        return False  # Its exception evidence must prove this operation unavailable.
    if (path_section_delete.applies(request) or path_section_add.applies(request)) and rule["id"] == "assignment_impact":
        return True
    if trigger == "cap_reference":
        if request.get("task") == "manage-learning-paths":
            # A public create with no CAP selection uses no CAP association
            # input. All-items scope is assessed separately by assess_scope.
            return bool(request.get("cap_number") or request.get("cap_intent")
                        or request.get("scope", {}).get("unified_listing")
                        or request.get("scope", {}).get("private_audience"))
        if request.get("scope", {}).get("unified_listing") is True:
            return True
        if contract(request["task"])["scope"] == "cap" and (request.get("cap_number") or request["operation"] == "create"):
            return True
    if trigger == "lifecycle" and request["operation"] in ("activate", "deactivate", "reactivate", "retire", "cancel", "reschedule", "close", "delete"):
        return True
    if trigger == "mutation":
        return request["operation"] != "read"
    if trigger == "always":
        return True
    if trigger.startswith("operation:"):
        return request["operation"] in trigger[10:].split(",")
    return request.get("scope", {}).get(trigger) is True


def loader_observation(evidence, schema, registration):
    """Record owner-collected metadata, not permission or operation support."""
    return {**{k: evidence[k] for k in ("binding", "checked_at", "expires_at")},
            "provider": "core.data-loader", "source": "load_business_object_schema",
            "registration": registration, "business_object_id": str(schema.business_object_id),
            "sections": {k: list(v.attribute_names) for k, v in schema.sections_by_discriminator.items()}}


def assess_loader_access(request, evidence, now=None):
    """Absent loader audit may use disclosed Fusion enforcement, never fake grants."""
    if (isinstance(evidence, dict) and validate_envelope(request, evidence, now)
            and evidence.get("knownDenial") is True):
        return result("loader_access", "missing", "current request evidence",
                      "Resolve the observed authorization denial; compatibility cannot override it",
                      grantsVerified=False)
    checked = audit_check(request, evidence, "loader_access", "core.data-loader", request["operation"], now)
    if checked["status"] != "unverified":
        return {**checked, "grantsVerified": checked["status"] == "satisfied"}
    if (request.get("execution_route", "data_loader") != "data_loader"
            or not validate_envelope(request, evidence, now)
            or evidence.get("identity") != {"userName": request["principal"], "source": "verified_oauth_subject"}
            or evidence.get("read_failures") or evidence.get("identity_failure")
            or evidence.get("knownDenial", False) is not False):
        return checked
    # A supplied invalid audit is never discarded in favor of compatibility.
    if "access_audit" in evidence:
        audit = evidence["access_audit"]
        if (not isinstance(audit, dict) or audit.get("owner") != "hcm-security"
                or not isinstance(audit.get("report_reference"), str) or not audit["report_reference"].strip()
                or not isinstance(audit.get("rows"), list) or not audit["rows"]):
            return checked
        for row in audit["rows"]:
            if (not isinstance(row, dict) or row.get("userName") != request["principal"]
                    or not isinstance(row.get("resource"), str) or not row["resource"]
                    or not isinstance(row.get("operation"), str) or not row["operation"]
                    or row.get("decision") != "allow"):
                return checked
            if row["resource"] == "core.data-loader":
                return checked  # Wrong-operation or otherwise unusable loader audit.
    observations = evidence.get("read_observations", {})
    fact = observations.get("loader_registration", {}) if isinstance(observations, dict) else {}
    if (not isinstance(fact, dict) or not validate_envelope(request, fact, now)
            or fact.get("provider") != "core.data-loader" or not fact.get("source")
            or not fact.get("business_object_id") or not isinstance(fact.get("registration"), dict)
            or not fact["registration"] or not isinstance(fact.get("sections"), dict)
            or contract(request["task"])["resource"] not in fact["sections"]
            or not all(isinstance(v, list) and v for v in fact["sections"].values())):
        return checked
    return result("loader_access", "assessed", fact["source"],
                  "Write grants remain unverified. Complete task and loader validation and exact-load approval; Fusion enforces the approved operation. Stop on denial.",
                  grantsVerified=False, knownDenial=False, enforcement="core.data-loader",
                  checked_at=fact["checked_at"])


def permits_loader_assessment(check):
    audience = (check.get('requirement') in ('learner_audience', 'person_data_scope')
                and check.get('assessment_policy') == 'self_paced_audience')
    course_audience = (check.get('requirement') == 'learner_audience'
                       and check.get('assessment_policy') == 'course_audience')
    bounded_section = (check.get("requirement") in ("functional_access", "object_scope")
                       and check.get("assessment_policy") in ("learning_path_section_delete", "learning_path_section_add"))
    return ((check.get("requirement") == "loader_access" or bounded_section or audience or course_audience)
            and check.get("status") == "assessed"
            and check.get("grantsVerified") is False and check.get("knownDenial") is False
            and check.get("enforcement") == "core.data-loader")


def dependency(request, rule, fact, now=None, foundations=None):
    if (rule['id'] == 'language' and request.get('intake_reference_version') == 1
            and ('learningItemSupportedLanguages' in request.get('inputs', {})
                 or 'learningItemSupportedLanguages' in request.get('reference_intents', {}))):
        from self_paced_references import validate_language
        try:
            validate_language(request, fact, now=now)
            return result('language', 'satisfied', 'self_paced_references.v1', 'Content language names resolved to current enabled values.')
        except ValueError as error:
            return result('language', 'unverified', 'self_paced_references.v1', str(error))
    def answer(status, action):
        return result(rule["id"], status, rule["source"], action,
                      provider=rule["provider"], route=rule["route"],
                      checked_at=fact.get("checked_at") if validate_envelope(request, fact, now) else None)
    if request.get('task') == 'manage-courses':
        snapshot = (foundations or {}).get('field_update_snapshot') or {}
        if rule['id'] == 'learner_audience' and private_cap.private(snapshot.get('course')) and not private_cap.audience_intent(request):
            # Observed private state is not an audience edit. The dedicated gate
            # and field validator still reject every unsupported mixed request.
            return answer('not_applicable', 'Existing Private visibility; audience configuration is not requested')
        if rule['id'] == 'private_cap_preservation' and applies(rule, request):
            try:
                if not validate_envelope(request, snapshot, now):
                    raise ValueError(private_cap.CODE + ': fresh Course observation required')
                qualification = private_cap.assess(request, snapshot, now)
                return answer('satisfied' if qualification else 'not_applicable',
                              'Source-backed audience expectations bound; independent audience verification remains separate' if qualification else 'Observed Public Course')
            except ValueError as exc:
                return answer('unverified', str(exc))
    if not applies(rule, request):
        return answer("not_applicable", "Retain trigger; reassess if requested scope changes")
    if request.get('creation_adapter') == 1 and request.get('task') == 'manage-learning-paths' and request.get('operation') == 'create' and rule['id'] in ('loader_registration','path_graph'):
        from learning_path_creation import assess as assess_creation
        decision = assess_creation(request, (foundations or {}).get('creation'), now)
        return answer(decision['status'], decision['reason'])
    if rule['kind'] == 'course_audience':
        if request.get('operation') != 'update' or not request.get('object_key'):
            return answer('unsupported', 'Course audiences require a separate audience-only update after verified Private Course creation; retain selections for that handoff')
        from course_audience import assess as course_audience_assess
        assessment = course_audience_assess(request, fact, now)
        return {**answer(assessment['status'], assessment['reason']),
                **{k: assessment[k] for k in ('grantsVerified', 'knownDenial', 'enforcement',
                                             'assessment_policy', 'warnings') if k in assessment}}
    if rule['kind'] == 'learning_path_audience':
        from learning_path_audience import assess as path_audience_assess
        assessment = path_audience_assess(request, fact, now)
        return {**answer(assessment['status'], assessment['reason']),
                **{k:assessment[k] for k in ('audience_linking_ready','correction_required','warnings') if k in assessment}}
    if rule['kind'] == 'event_update':
        from event_update import assess as assess_update
        checked = assess_update(request, fact, now)
        return {**answer(checked['status'], 'Verify current parent, preserved activities and exact update delta'),
                'warnings': checked['warnings']}
    if rule['kind'] == 'event_audience':
        from event_audience import assess as assess_audience
        checked = assess_audience(request, fact, now)
        return answer(checked['status'], checked['reason'])
    if rule['kind'] == 'self_paced_audience':
        from self_paced_audience import assess as audience_assess
        assessment = audience_assess(request, fact, now)
        return {**answer(assessment['status'], assessment['reason']),
                **{k: assessment[k] for k in ('grantsVerified', 'knownDenial', 'enforcement',
                                             'assessment_policy', 'warnings') if k in assessment}}
    if rule['id'] == 'person_data_scope':
        from self_paced_audience import audience_only_people, assess as assess_audience
        if audience_only_people(request):
            # Only audience people use this bounded policy. Author/instructor
            # and other person references retain the ordinary owner evaluation.
            assessment = assess_audience(request, (foundations or {}).get('learner_audience'), now)
            if assessment['status'] in ('satisfied', 'assessed'):
                return {**answer('assessed', 'Exact audience people resolved under the current principal. Person-profile mappings and write grants remain unverified; Fusion enforces the approved audience load.'),
                        'grantsVerified': False, 'knownDenial': False, 'enforcement': 'core.data-loader',
                        'assessment_policy': 'self_paced_audience'}
            return answer('unverified', assessment['reason'])
    if rule['id'] == 'questionnaire' and request.get('task') == 'manage-self-paced-learning':
        from self_paced_assessment import applies as assessment_applies
        if assessment_applies(request):
            assessment = content_contract.assess(request, (foundations or {}).get('child_eligibility', fact), now)
            return answer(assessment['status'], assessment['reason'])
    if rule['kind'] == 'self_paced_snapshot' or (spl_state.applies(request) and request.get('operation') != 'create'
            and rule['id'] in ('content_readiness', 'assignment_impact', 'lifecycle')):
        assessment = spl_state.assess(request, (foundations or {}).get('self_paced_snapshot'), now)
        return {**answer(assessment['status'], assessment['reason']), 'warnings': assessment['warnings']}
    if rule["id"] == "cap_readiness" and event_contract.applies(request):
        cap_number = request.get("cap_number")
        if not isinstance(cap_number, str) or not cap_number.strip():
            if request.get('cap_intent') == 'system_default':
                return answer('missing', 'Resolve the accepted default through the CAP owner and retain its exact cap_number; do not ask for the choice again.')
            return answer("missing", "Offer the default Catalog Administration Profile first. Ask for a name or number only if the user chooses another profile; resolve the accepted choice through the CAP owner.")
    if rule["id"] == "child_eligibility" and event_contract.applies(request):
        assessment = event_contract.assess(request, fact, now)
        return answer(assessment["status"], assessment["reason"])
    if rule["kind"] == "learning_path_item_selection":
        assessment = path_activities.assess(request, fact, now)
        return {**answer(assessment["status"], assessment["reason"]),
                "resolved_items": assessment["resolved"]}
    if rule['kind'] == 'learning_path_evaluation':
        from learning_path_evaluation import assess as assess_evaluation
        decision = assess_evaluation(request, fact, now)
        return answer(decision['status'], decision.get('reason', 'Evaluation qualified for the selected path'))
    if rule["kind"] == "learning_path_duplicate_title":
        assessment = path_duplicates.assess(request, fact, now)
        return {**answer(assessment["status"], assessment["reason"]),
                "duplicate_matches": assessment["matches"]}
    if rule["kind"] == "unsupported":
        return answer("unsupported", rule["failure"])
    if rule['kind'] == 'course_copy':
        assessment = course_copy.assess(request, fact, now)
        return answer(assessment['status'], assessment['reason'])
    if rule["kind"] == "course_association":
        owner = course_combined if course_combined.applies(request) else course_association
        assessment = owner.assess(request, fact, (foundations or {}).get("child_eligibility"), now)
        return answer(assessment["status"], assessment["reason"])
    if rule["kind"] == "course_field_update" or (course_fields.applies(request) and rule["id"] in ("assignment_impact", "course_dates")):
        assessment = course_fields.assess(request, (foundations or {}).get("field_update_snapshot"), now)
        return answer(assessment["status"], assessment["reason"])
    if rule["kind"] == "course_parent_identity":
        assessment = course_parent.assess(request, fact, now)
        return {**answer(assessment["status"], assessment["reason"]), "matches": assessment["matches"]}
    if rule["kind"] == "course_activation" or (course_activation.applies(request) and rule['id'] in ('lifecycle', 'course_dates')):
        facts = foundations or {}
        lifecycle = facts.get('lifecycle')
        if (rule['id'] == 'lifecycle' and validate_envelope(request, lifecycle, now)
                and lifecycle.get('provider') == rule['provider'] and lifecycle.get('source')
                and any(c.get('result') == 'fail' for c in lifecycle.get('checks', []))):
            return answer('missing', 'Current lifecycle evidence explicitly denies the transition')
        assessment = course_activation.assess(request, facts.get("activation_snapshot"), facts.get("content_readiness"), facts.get("assignment_impact"), now)
        return {**answer(assessment["status"], assessment["reason"]), "warnings": assessment.get("warnings", [])}
    if rule["kind"] == "course_spl_selection":
        assessment = course_children.assess(request, fact, now)
        return {**answer(assessment["status"], assessment["reason"]),
                "candidates": assessment["candidates"]}
    if rule["kind"] == "self_paced_content":
        assessment = content_contract.assess(request, fact, now)
        return answer(assessment["status"], assessment["reason"])
    if rule["id"] == "binary_content" and content_contract.binary_applies(request):
        assessment = content_contract.assess(request, (foundations or {}).get("child_eligibility"), now)
        return answer(assessment["status"], assessment["reason"])
    if (not validate_envelope(request, fact, now) or fact.get("provider") != rule["provider"]
            or not fact.get("source")):
        return answer("unverified", "Run " + rule["route"] + "; " + rule["failure"])
    kind = rule["kind"]
    if kind == "self_paced_text_fields":
        assessment = text_fields.assess(request, fact, now)
        return {**answer(assessment["status"], "Resolve text-field findings; retain existing access and approval gates"),
                "text_fields": assessment}
    if kind == "capability" and fact.get("capability") == "unsupported":
        return answer("unsupported", "The current task-owned contract does not support this exact child operation; retain the requested work")
    if kind == "dff":
        if request.get('task') == 'manage-learning-paths':
            if request.get('dff_values'):
                from learning_path_dff_load import assess as assess_path_dff
                finding = assess_path_dff(request, fact, now)
                return answer(finding['status'], finding['reason'])
            from learning_path_dff import inspect as inspect_path_dff
            try:
                finding = inspect_path_dff(fact.get('describe', {}), fact.get('context_children', {}),
                                          request.get('dff_values', {}), operation=request['operation'])
                return answer(finding['status'], finding['reason'])
            except (ValueError, TypeError, KeyError) as error:
                return answer('unverified', str(error))
        if request.get('task') == 'manage-courses':
            import course_dff
            assessed = course_dff.execution_blocker(request.get('dff_values', {}), fact.get('describe', {}))
            if request.get('dff_values') and fact.get('course_mapping', {}).get('status') == 'blocked':
                assessed = fact['course_mapping']
            return answer(assessed['status'] if assessed['status'] in ('satisfied', 'missing') else 'unverified', assessed['reason'])
        try:
            contexts = rule["contexts"]
            values = request.get("dff_values", {})
            for context in contexts:
                child = "learningItemDFF" if context == "WLF_LEARNING_ITEM" else fact.get("context_children", {}).get(context)
                if not child:
                    return answer("unverified", "Resolve deployed child metadata for " + context + "; do not invent a child route")
                inherited = ["LearningItemId", "LearningItemType", "EffectiveStartDate", "EffectiveEndDate"]
                if context == "WLF_LI_SPECIALIZATION":
                    attributes = fact["describe"]["Resources"]["learningPaths"]["children"][child]["attributes"]
                    keys = [a for a in attributes if a.get("name") == "SpecializationId"]
                    if (len(keys) == 1 and (keys[0].get("type") == "integer"
                            or (keys[0].get("type") == "string" and keys[0].get("format") == "BigInt"))
                            and keys[0].get("hasDefaultValueExpression") is True
                            and keys[0].get("properties", {}).get("DISPLAYHINT") == "Hide"):
                        inherited.append("SpecializationId")
                found = assess_dff(fact["describe"], contract(request["task"])["resource"], child,
                                   values.get(child, {}), inherited_fields=inherited)
                if found["missing_required"]:
                    return answer("missing", "Supply required deployed DFF segments: " + ", ".join(found["missing_required"]))
            if values:
                return answer("unverified", "Run the task's context/value-set and artifact-mapping validation; metadata alone does not validate supplied values")
        except (KeyError, TypeError, ValueError):
            return answer("unverified", "Obtain complete deployed metadata for every applicable DFF context")
        return answer("satisfied", "No unresolved required global segments; context-dependent metadata must still be resolved when applicable")
    if kind == "profile":
        observations = fact.get("observations", [])
        if (rule['id'] == 'completion_policy' and rule['when'] == 'uploaded_completion_policy'
                and rule['codes'] == ['ORA_WLF_ROLLUP_ON_COMPLETION']):
            if len(observations) != 1:
                return answer('unverified', 'Obtain one complete completion-policy observation')
            row = observations[0]
            if (row.get('code') != rule['codes'][0]
                    or row.get('evidenceState') != 'observed_completion_policy'
                    or any(row.get(k) is not True for k in
                           ('definitionConfirmed', 'siteReadComplete', 'effectiveReadComplete'))
                    or any(k not in row or row[k] not in (None, 'Y', 'N') for k in ('site', 'effective'))):
                return answer('unverified', 'Resolve completion-profile identity and complete value reads')
            return answer('satisfied', 'Preserve existing completion timing without a profile write. '
                          'Unset values remain unset; no runtime default is inferred. '
                          'Learner completion timing still requires validation.')
        for code in rule["codes"]:
            rows = [r for r in observations if r.get("code") == code]
            if len(rows) != 1 or not {"site", "effective"} <= rows[0].keys():
                return answer("unverified", "Read configured Site and signed-in effective values separately")
            if rows[0].get("evidenceState", "complete") != "complete":
                return answer("unverified", "The profile definition is known but its signed-in effective value is unresolved; use the declared profile provider rather than treating the setting as absent")
            if rows[0]["site"] != "Y" or rows[0]["effective"] != "Y":
                return answer("missing", "Present the mismatched Site/effective setting; route changes separately for approval")
        return answer("satisfied", "Retain distinct configured and effective observations")
    if kind == "reference":
        matches = fact.get("matches")
        if fact.get("complete") is not True or not isinstance(matches, list):
            return answer("unverified", "Complete the authoritative paginated reference lookup")
        if len(matches) != 1:
            return answer("missing" if not matches else "unverified", "Resolve one exact active reference without choosing an ambiguous match")
        row = matches[0]
        if row.get("key") != request.get("references", {}).get(rule["id"]):
            return answer("unverified", "Bind reference evidence to the requested technical identity")
        if type(row.get("active")) is not bool:
            return answer("unverified", "Obtain the reference's active-state evidence")
        if row.get("active") is False:
            return answer("missing", "Use an active reference; do not replace the requested value automatically")
        if any(row.get(k) != request.get("reference_constraints", {}).get(rule["id"], {}).get(k)
               or row.get(k) is None for k in rule.get("match_fields", [])):
            return answer("unverified", "Verify version, subscriber, purpose or resource-type compatibility")
        return answer("satisfied", "Identity evidence is not association permission")
    # Owner evaluations must contain the complete named findings, not a single
    # user assertion of readiness. Their origin is reviewed in the workflow.
    checks = fact.get("checks")
    if not isinstance(checks, list) or any(not isinstance(c, dict) for c in checks):
        return answer("unverified", rule["failure"])
    for name in rule["checks"]:
        rows = [c for c in checks if c.get("name") == name]
        if len(rows) != 1 or rows[0].get("result") not in ("pass", "fail") or not rows[0].get("evidence_ref"):
            return answer("unverified", "Obtain attributable " + name + " evidence; " + rule["failure"])
        if rows[0]["result"] == "fail":
            return answer("missing", name + " failed; " + rule["failure"])
    return answer("satisfied", "Retain provider findings and exact request binding")


def assess(request, evidence=None, *, stage="early", now=None, artifact_bytes=None, captured_records=None, course_event=None, spl_event=None, event_event=None, path_event=None):
    """Single selected row/group; no mutation, approval, or artifact rewriting."""
    if stage not in ("early", "final"):
        raise ValueError("Stage must be early or final")
    binding(request)
    if request.get("execution_route", "data_loader") not in ("data_loader", "direct_rest"):
        raise ValueError("Unknown execution route; never select a fallback automatically")
    if not isinstance(request.get("scope", {}), dict):
        raise ValueError("scope must be an explicit normalized trigger map")
    policy = requirements(request["task"])
    known = {r["when"] for r in policy["requirements"] if ":" not in r["when"]}
    if any(k not in known or type(v) is not bool for k, v in request.get("scope", {}).items()):
        raise ValueError("Unknown or non-boolean scope trigger; normalize intent without dropping requested work")
    evidence = evidence if isinstance(evidence, dict) else {}
    access = assess_access(request, evidence, now)
    checks = [access]
    if request["operation"] != "read":
        checks.append(assess_scope(request, access, evidence.get("cap"), evidence.get("object_access"), now))
        if request.get("execution_route", "data_loader") == "data_loader":
            checks.append(assess_loader_access(request, evidence, now))
    if (path_section_delete.applies(request) and access['status'] == 'unverified'
            and path_section_delete.assessable(request, evidence, checks[-1], now)):
        for check in checks[:2]:
            if check['status'] == 'unverified':
                check.update(status='assessed', grantsVerified=False, knownDenial=False,
                             enforcement='core.data-loader', assessment_policy='learning_path_section_delete',
                             next_action='Section-delete permissions remain unverified. Present this limitation in the single Data Loader approval; Fusion enforces permissions. No separate waiver is required.')
    if (path_section_add.applies(request) and access['status'] == 'unverified'
            and path_section_add.assessable(request, evidence, checks[-1], now)):
        for check in checks[:2]:
            if check['status'] == 'unverified':
                check.update(status='assessed', grantsVerified=False, knownDenial=False,
                             enforcement='core.data-loader', assessment_policy='learning_path_section_add',
                             next_action='Child-create permissions remain unverified. Disclose this in the single Data Loader approval; Fusion enforces permissions. No separate waiver is required.')
    facts = evidence.get("foundations", {}) if validate_envelope(request, evidence, now) else {}
    if not isinstance(facts, dict):
        facts = {}
    if request['task'] == 'manage-self-paced-learning' and request.get('audience_intent'):
        from self_paced_audience import access_assessment
        try:
            access_assessment(request, evidence, now)
        except (ValueError, KeyError, TypeError):
            checks.append(result('audience_access', 'missing', 'self_paced_audience.access_assessment',
                                 'Resolve the current audience, directory or loader access failure before approval.'))
    if request.get("execution_route") == "direct_rest" and request["operation"] != "read":
        exception = {"id": "direct_rest_exception", "when": "mutation", "kind": "evaluation",
                     "provider": "learning-catalog." + request["task"], "source": "Task Route Summary and runbook-handoff.md",
                     "route": "Existing documented Direct REST exception only; no automatic fallback",
                     "checks": ["declared_exception", "loader_operation_unavailable", "exact_payload", "current_state"],
                     "failure": "Resolve exact exception evidence; retain immediate pre-write checks and exact approval"}
        checks.append(dependency(request, exception, facts.get("direct_rest_exception"), now))
    for rule in policy["requirements"]:
        if (request['task']=='manage-learning-paths' and request.get('operation')=='create'
                and rule['id']=='cap_readiness' and request.get('cap_number')
                and rule['id'] not in facts
                and 'cap_readiness' in evidence.get('read_observations',{}) and applies(rule,request)):
            from learning_path_bulk_references import assess_cap
            checks.append(assess_cap(request,evidence,rule,now))
        elif (event_event is not None and stage == 'final' and request['task'] == 'manage-events'
                and rule['id'] in ('loader_registration', 'cap_readiness', 'event_graph')
                and rule['id'] not in facts and applies(rule, request)):
            from event_session_readiness import assess as assess_event_observation
            checks.append(assess_event_observation(request, evidence, rule, event_event, now))
        elif (request['task'] == 'manage-self-paced-learning' and request.get('operation') in ('create', 'update', 'activate', 'deactivate')
                and rule['id'] in ('loader_registration', 'cap_readiness')
                and rule['id'] not in facts and applies(rule, request)):
            from self_paced_update_readiness import assess as assess_spl_observation
            checks.append(assess_spl_observation(request, evidence, rule, now))
        elif (course_event is not None and stage == 'final' and request['task'] == 'manage-courses'
                and rule['id'] in ('loader_registration', 'cap_readiness')
                and rule['id'] not in facts and applies(rule, request)):
            from course_session_readiness import assess as assess_course_observation
            checks.append(assess_course_observation(request, evidence, rule, course_event, now))
        else:
            checks.append(dependency(request, rule, facts.get(rule["id"]), now, facts))
    if stage == "final" and path_section_add.applies(request):
        selected = path_activities.assess(request, facts.get('child_eligibility'), now)
        valid = selected['status'] == 'satisfied' and path_section_add.validate_capture(
            request, captured_records, selected['resolved'])
        checks.append(result('section_add_capture', 'satisfied' if valid else 'unverified',
            'learning_path_section_add.validate_capture',
            'Match the exact prepared new section/activity rows, resolved catalog items and existing path; no parent mutation'))
    if stage == "final" and path_section_delete.applies(request):
        checks.append(result('section_delete_capture',
            'satisfied' if path_section_delete.validate_capture(request, captured_records) else 'unverified',
            'learning_path_section_delete.validate_capture',
            'Require exactly one section DELETE bound to the selected path and section; no root or activity mutations'))
    if stage == 'final' and request['task'] == 'manage-learning-paths' and not request.get('dff_values'):
        deployed_dff = set(facts.get('required_dff', {}).get('context_children', {}).values())
        if any(section.get('discriminator') in deployed_dff and section.get('rows')
               for source in captured_records or [] for section in source.get('sections', [])):
            checks.append(result('learning_path_dff_capture', 'unverified',
                'learning_path_dff_load.validate_records', 'Unrequested DFF rows are present in the live capture'))
    if stage == 'final' and request['task'] == 'manage-learning-paths' and request.get('dff_values'):
        from learning_path_dff_load import validate_records as validate_dff_records
        issues = validate_dff_records(request, facts.get('required_dff'), captured_records, now)
        checks.append(result('learning_path_dff_capture', 'unverified' if issues else 'satisfied',
            'learning_path_dff_load.validate_records', '; '.join(issues) if issues else 'Exact DFF capture matches qualified segments and keys'))
    if stage == 'final' and request['task'] == 'manage-learning-paths' and (
            request.get('operation') == 'create' or 'evaluation' in request.get('inputs', {})):
        from learning_path_evaluation import validate_records
        issues = validate_records(request, facts.get('evaluation'), captured_records, now)
        checks.append(result('learning_path_evaluation_capture', 'unverified' if issues else 'satisfied',
            'learning_path_evaluation.validate_records', '; '.join(issues) if issues else
            'Captured feedback matches the selected path evaluation intent'))
    if stage == "final" and path_duplicates.applies(request):
        issues = path_duplicates.validate_records(request, facts.get("duplicate_title"), captured_records, now)
        checks.append(result("learning_path_duplicate_artifact", "unverified" if issues else "satisfied",
                             "learning_path_duplicate_check.validate_records", "; ".join(issues) if issues else
                             "Live captured rows create the Learning Path title checked for duplicates"))
    if stage == 'final' and spl_state.applies(request) and request.get('artifact_sha256') is not None:
        issues = spl_state.validate_artifact(request, facts, artifact_bytes, now)
        checks.append(result('self_paced_write_artifact', 'unverified' if issues else 'satisfied',
                             'self_paced_state.validate_artifact', '; '.join(issues) if issues else 'Exact SPL bytes match validated intent'))
    course_capture_check = None
    if course_event is not None:
        if request['task'] != 'manage-courses' or request.get('execution_route', 'data_loader') != 'data_loader':
            raise ValueError('Course session capture cannot validate another task or route')
        if stage == 'final':
            from course_capture import validate
            try:
                validated = validate(request, facts, course_event, now)
                course_capture_check = result('course_captured_input', 'satisfied', 'course_capture.validate',
                    'Core owns serialization and the single live-session approval',
                    row_count=validated['row_count'], warnings=validated['warnings'])
            except (ValueError, KeyError, TypeError, AttributeError):
                course_capture_check = result('course_captured_input', 'unverified', 'course_capture.validate',
                    'Resolve current registration and exact captured Course input before preview')
            checks.append(course_capture_check)
    if stage == "final" and course_event is None and request["task"] == "manage-courses" and (
            course_children.association_requested(request) or course_activation.applies(request)
            or course_parent.applies(request) or course_fields.applies(request)):
        from course_write_preflight import validate_final
        issues = validate_final(request, facts, artifact_bytes, now)
        checks.append(result("course_write_artifact", "unverified" if issues else "satisfied",
                             "course_write_preflight.validate_final", "; ".join(issues) if issues else
                             "Exact Course bytes match the retained parent, association or activation intent"))
    event_capture_check = None
    if event_event is not None:
        if request['task'] != 'manage-events' or request.get('execution_route', 'data_loader') != 'data_loader':
            raise ValueError('Event capture cannot validate another task or route')
        if stage == 'final':
            from event_capture import validate as validate_event_capture
            try:
                validated = validate_event_capture(request, facts, event_event, now)
                event_capture_check = result('event_captured_input', 'satisfied', 'event_capture.validate',
                                             'Core owns serialization and the single live approval', row_count=validated['row_count'])
            except (ValueError, KeyError, TypeError, AttributeError):
                event_capture_check = result('event_captured_input', 'unverified', 'event_capture.validate',
                                             'Resolve exact captured Event input and current owner evidence')
            checks.append(event_capture_check)
    if stage == "final" and event_event is None and event_contract.applies(request):
        issues = (["Validate the exact final Event DAT/ZIP bytes"] if artifact_bytes is None else
                  event_contract.validate_artifact(request, facts.get("child_eligibility"), artifact_bytes, now))
        checks.append(result("event_activity_artifact", "unverified" if issues else "satisfied",
                             "event_activity_contract.validate_artifact",
                             "; ".join(issues) if issues else "Retain exact Event/activity bytes for existing approval"))
    spl_current = request['task'] == 'manage-self-paced-learning' and request.get('artifact_sha256') is None
    spl_capture_check = None
    if stage == 'final' and spl_current:
        from self_paced_load_session import validate_captured
        spl_capture_check = validate_captured(request, evidence, spl_event or {}, now)
        checks.append(result('self_paced_captured_input',
            'satisfied' if spl_capture_check['status'] == 'inputs_validated' else 'unverified',
            'self_paced_load_session.validate_captured',
            spl_capture_check.get('message', 'Exact captured input validated; retain the live Core session')))
    if stage == "final" and not spl_current and request["task"] == "manage-self-paced-learning" and (
            content_contract.applies(request) or artifact_bytes is not None):
        issues = (["Validate the exact final DAT/ZIP content bytes"] if artifact_bytes is None else
                  content_contract.validate_artifact(request, facts.get("child_eligibility"), artifact_bytes, now))
        checks.append(result("content_artifact", "unverified" if issues else "satisfied",
                             "self_paced_content_contract.validate_artifact",
                             "; ".join(issues) if issues else "Retain exact content bytes for existing load approval"))
    if stage == "final" and not spl_current and text_fields.applies(request):
        assessment = text_fields.assess(request, facts.get("self_paced_text_fields"), now)
        proof = facts.get("self_paced_text_artifact")
        if artifact_bytes is not None and validate_envelope(request, evidence, now):
            proof = text_fields.artifact_evidence(request, assessment, artifact_bytes, evidence)
        checked = text_fields.verify_artifact_evidence(request, assessment, proof, now)
        checks.append(result("self_paced_text_artifact", "satisfied" if checked else "unverified",
                             "self_paced_text_fields.validate_artifact",
                             "Validate exact final DAT/ZIP bytes against text decisions before the existing approval",
                             artifact_evidence=proof))
    final = result("final_artifact", "unverified", "references/preflight-contract.md",
                   "Run existing task validation against the final immutable artifact before exact loader approval")
    if stage == 'final' and course_copy.applies(request):
        final = result('final_artifact',
                       'satisfied' if course_copy.validate_payload(request, facts.get('copy_snapshot'), artifact_bytes, now) else 'unverified',
                       'course_copy_contract.validate_payload',
                       'Retain the exact Copy action body in its live approval session; saved proposals cannot execute')
    elif stage == 'final' and event_capture_check is not None:
        final = result('final_artifact', event_capture_check['status'], 'event_capture.validate',
                       'Exact captured Event input validated; no archive or approval files')
    elif stage == 'final' and request['task'] == 'manage-events' and request['operation'] == 'update':
        final = result('final_artifact', 'unverified', 'event_capture.validate',
                       'Draft updates require Core live captured input; saved artifact approval is not supported')
    elif stage == 'final' and spl_current:
        final = result('final_artifact', 'satisfied' if spl_capture_check['status'] == 'inputs_validated' else 'unverified',
                       'self_paced_load_session.validate_captured', 'Validate Core captured inputs before its single approval; no archive hash is required')
    elif stage == 'final' and course_capture_check is not None:
        final = result('final_artifact', course_capture_check['status'], 'course_capture.validate',
                       'Exact captured input validated; Core serializes and binds approval in memory')
    elif stage == "final":
        interactive_path = path_duplicates.applies(request) or (
            request.get("task") == "manage-learning-paths"
            and request.get("operation") in ("activate", "delete_section", "create_section")
            and request.get("execution_route") == "data_loader")
        digest_field = "capture_fingerprint" if interactive_path else "artifact_sha256"
        artifact = request.get(digest_field, "")
        proof = facts.get("final_artifact", {})
        capture_matches = (not interactive_path or
                           isinstance(captured_records, list) and bool(captured_records)
                           and fingerprint(captured_records) == artifact)
        if (isinstance(artifact, str) and re.fullmatch(r"[a-f0-9]{64}", artifact)
                and capture_matches and validate_envelope(request, proof, now)
                and proof.get("provider") == "learning-catalog." + request["task"]
                and proof.get(digest_field) == artifact and proof.get("source")
                and proof.get("validation_result") == "passed" and proof.get("blocking_findings") == []
                and isinstance(proof.get("checks_executed"), list)
                and set(policy["final_checks"]) <= set(proof["checks_executed"])):
            final = result("final_artifact", "satisfied", proof["source"],
                           "Use the retained capture for the live loader's single approval" if interactive_path
                           else "Pass exact immutable artifact to the existing executor's single approval")
    if request.get('creation_adapter') == 1 and request.get('task') == 'manage-learning-paths' and request.get('operation') == 'create':
        from learning_path_creation import validate_event
        try:
            validated_path = validate_event(request, evidence or {}, path_event or {}, now)
            final = result('final_artifact', validated_path['status'], validated_path['source'], 'Exact live creation capture validated')
        except (ValueError, KeyError, TypeError, AttributeError) as error:
            final = result('final_artifact', 'unverified', 'learning_path_creation.validate_event', str(error))
    checks.append(final)
    for check in checks:
        check["affected_scope"] = request.get("row_id", "selected_request")
        check.setdefault("checked_at", evidence.get("checked_at") if validate_envelope(request, evidence, now) else None)
    from event_catalog_choice import defer as defer_event_catalog_feature
    feature_warnings = defer_event_catalog_feature(request, evidence, checks, now)
    blockers = [c for c in checks if c["status"] not in ("satisfied", "not_applicable")
                and not permits_loader_assessment(c)
                and not (feature_warnings and c['requirement'] == 'unified_listing'
                         and c.get('feature_deferred_by_user') is True)]
    return {"status": "ready_for_exact_approval" if not blockers else "proposal_only",
            "proposal_allowed": True, "execution_approval_ready": not blockers,
            "checks": checks, "blockers": blockers,
            "warnings": feature_warnings + [c["next_action"] for c in checks if permits_loader_assessment(c)] +
                        [w for c in checks if c['requirement'] in ('self_paced_snapshot', 'learner_audience') for w in c.get('warnings', [])],
            "retained_request": deepcopy(request),
            "diagnostics": (deepcopy(evidence.get('read_failures', [])) +
                ([deepcopy(evidence['foundations']['registration_qualification_diagnostic'])]
                 if evidence.get('foundations', {}).get('registration_qualification_diagnostic') else [])) if isinstance(evidence, dict) else [],
            "binding": binding(request), "write_eligible": False, "side_effects": [],
            "assessed_at": (now or datetime.now(timezone.utc)).isoformat()}


def assess_batch(requests, evidence_by_row=None, *, stage="early", now=None, captured_records=None):
    ids = [r.get("row_id") for r in requests]
    if not requests or any(not isinstance(i, str) or not i for i in ids) or len(set(ids)) != len(ids):
        raise ValueError("Every selected row/group requires a unique row_id")
    evidence_by_row = evidence_by_row or {}
    rows = [assess(r, evidence_by_row.get(r["row_id"]), stage=stage, now=now, captured_records=captured_records) for r in requests]
    path_requests = [r for r in requests if path_duplicates.applies(r)]
    if stage == "final" and path_requests:
        # A bulk approval must cover every captured path create exactly once.
        try:
            roots = path_duplicates.captured_roots(captured_records)
            expected = [(path_duplicates.title(r),
                         r.get("inputs", {}).get("learning_path", {}).get("PathImportKey"))
                        for r in path_requests]
            actual = [(r.get("learningItemTitle"), r.get("PathImportKey")) for r in roots]
            if len(path_requests) == 1 and expected[0][1] is None and len(actual) == 1:
                actual = [(actual[0][0], None)]
            complete = (len(set(expected)) == len(expected) and len(actual) == len(expected)
                        and sorted(actual) == sorted(expected)
                        and all(r.get("RestAction") == "POST" for r in roots))
        except (ValueError, TypeError, KeyError):
            complete = False
        if not complete:
            for req, report in zip(requests, rows):
                if path_duplicates.applies(req):
                    blocker = result("learning_path_capture_coverage", "unverified",
                                     "live Data Loader capture",
                                     "Validate every captured path create exactly once with its title and PathImportKey")
                    report["checks"].append(blocker)
                    report["blockers"].append(blocker)
                    report["execution_approval_ready"] = False
                    report["status"] = "proposal_only"
    # Two new grouped paths in the same input could both observe zero existing
    # matches. Reject repeated titles locally before either can be approved.
    incoming = {}
    for request, report in zip(requests, rows):
        if path_duplicates.applies(request):
            try:
                key = (request["environment"], request["host"], path_duplicates.title(request))
                incoming.setdefault(key, []).append(report)
            except ValueError:
                pass  # The per-row required duplicate gate already blocks it.
    for grouped in incoming.values():
        if len(grouped) > 1:
            for report in grouped:
                blocker = result("incoming_learning_path_duplicate_title", "missing", "task-local input grouping",
                                 "The selected input creates multiple Learning Paths with the same exact title; revise or explicitly select one group")
                blocker["affected_scope"] = report["retained_request"]["row_id"]
                blocker["checked_at"] = report.get("assessed_at")
                report["checks"].append(blocker)
                report["blockers"].append(blocker)
                report["execution_approval_ready"] = False
                report["status"] = "proposal_only"
    return {"rows": rows, "all_selected_ready": all(r["execution_approval_ready"] for r in rows),
            "ready_rows": [r["retained_request"]["row_id"] for r in rows if r["execution_approval_ready"]],
            "requires_explicit_subset_selection": any(r["execution_approval_ready"] for r in rows)
                and not all(r["execution_approval_ready"] for r in rows), "side_effects": []}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--evidence", type=Path)
    parser.add_argument('--deployment-observation', type=Path, help='Deprecated compatibility option; ignored')
    parser.add_argument("--stage", choices=("early", "final"), default="early")
    parser.add_argument("--execute-read", action="store_true")
    parser.add_argument("--project-root", type=Path)
    parser.add_argument("--no-proxy", action="store_true")
    parser.add_argument("--properties", type=Path, help="Explicit core OAuth environment properties")
    parser.add_argument("--token-cache", type=Path, help="Existing core OAuth token cache")
    parser.add_argument("--artifact", type=Path, help="Read-only final DAT/ZIP text mapping check; requires --stage final")
    args = parser.parse_args(argv)
    request = json.loads(args.request.read_text(encoding="utf-8"))
    evidence = json.loads(args.evidence.read_text(encoding="utf-8")) if args.evidence else None
    if args.execute_read:
        if not args.project_root:
            parser.error("--execute-read requires the selected active Run Book's --project-root")
        from catalog_foundations import collect
        request, evidence = collect(request, args.project_root, evidence, no_proxy=args.no_proxy,
                                    properties=args.properties, token_cache=args.token_cache,
                                    deployment_observation=None)
    if args.artifact and args.stage != "final":
        parser.error("--artifact requires --stage final")
    report = assess(request, evidence, stage=args.stage,
                    artifact_bytes=args.artifact.read_bytes() if args.artifact else None)
    print(json.dumps(report, indent=2))
    return 0 if report["execution_approval_ready"] else 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, KeyError, TypeError) as error:
        from self_paced_diagnostics import diagnostic
        print(json.dumps({"status": "proposal_only", "execution_approval_ready": False,
                          "side_effects": [], **diagnostic(error, 'preflight')}))
        raise SystemExit(2)
