"""Learning user-group preparation policy; no network or Fusion mutations."""
from __future__ import annotations

import copy
import uuid
from datetime import datetime, timezone
from pathlib import Path
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[5]
# Person resolution and grouping policy belong to Learning Audience. The batch
# adapter delegates file serialization to core's existing workbook writer.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import person_resolution
from parent_batch import split_parents, prepare_workbooks
from user_group_followup import participant_choice, title_uniqueness

VISIBILITY = {"open": "ORA_OPEN", "private": "ORA_PRIVATE",
              "ORA_OPEN": "ORA_OPEN", "ORA_PRIVATE": "ORA_PRIVATE"}
DEFAULT_ESS_VISIBILITY = "ORA_NONE"


def apply_processing_start(root, *, now=None):
    """Match the UI's create-time processing start; PATCH preserves omissions."""
    result = copy.deepcopy(root)
    changes = []
    value = result.get('reconcileStartDate')
    if result.get('RestAction') == 'POST' and (value is None or isinstance(value, str) and not value.strip()):
        instant = now if now is not None else datetime.now(timezone.utc)
        if instant.tzinfo is None or instant.utcoffset() is None:
            raise ValueError('Processing start requires a timezone-aware instant.')
        value = instant.astimezone(timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')
        result['reconcileStartDate'] = value
        changes.append({'field': 'reconcileStartDate', 'value': value,
                        'reason': 'New-group processing start, matching UI creation'})
    return result, changes


def replace_member_reference(intake, member_ref, person):
    """Apply an explicitly typed user correction to a copied intake proposal."""
    if not isinstance(intake, dict) or not isinstance(intake.get("members"), list):
        raise ValueError("Supply the parsed intake proposal.")
    normalized = person_resolution.normalize_reference(person)
    result = copy.deepcopy(intake)
    matches = [member for member in result["members"]
               if isinstance(member, dict) and member.get("row_ref") == member_ref]
    if len(matches) != 1:
        raise ValueError("A person correction must identify exactly one supplied member row.")
    matches[0]["person"] = normalized
    return result


def apply_visibility(root, *, ess_default=None, target=None):
    """Apply user-authorized create defaults with target-bound ESS validation.

    ess_default is an adapter result, not a customer intake field: code, target,
    source_ref and validated must all be retained from the selected workflow's
    enabled/effective lookup validation. The skill supplies default authority
    for ORA_NONE on every target; no separate user authorization is required.
    """
    if not isinstance(root, dict):
        raise ValueError("Group values must be an object.")
    result, changes = copy.deepcopy(root), []
    operation = result.get("RestAction")
    if operation not in {"POST", "PATCH"}:
        raise ValueError("Use an explicit POST or PATCH operation.")
    value = result.get("visibilityAdministrator")
    if value is None or isinstance(value, str) and not value.strip():
        if operation == "POST":
            result["visibilityAdministrator"] = "ORA_OPEN"
            changes.append({"field": "visibilityAdministrator", "value": "ORA_OPEN", "meaning": "Open", "reason": "PM create default"})
        else:
            result.pop("visibilityAdministrator", None)
    else:
        code = (VISIBILITY.get(value.strip(), VISIBILITY.get(value.strip().casefold()))
                if isinstance(value, str) else None)
        if code is None:
            raise ValueError("Group visibility must be Open or Private.")
        result["visibilityAdministrator"] = code
    ess = result.get("visibilityESS")
    if ess is None or isinstance(ess, str) and not ess.strip():
        result.pop("visibilityESS", None)
        if operation == "POST":
            if not isinstance(ess_default, dict) or ess_default.get("validated") is not True or not target or ess_default.get("target") != target or not ess_default.get("source_ref"):
                raise ValueError("Validate the ORA_NONE self-service default through resolve_learning_organization_ess_visibility on the selected target and retain enabled/effective lookup evidence; no default authorization question is required.")
            code = ess_default.get("code")
            if code != DEFAULT_ESS_VISIBILITY:
                raise ValueError("Self-service default lookup evidence must validate ORA_NONE on the selected target; preserve other codes only when explicitly supplied.")
            result["visibilityESS"] = DEFAULT_ESS_VISIBILITY
            changes.append({"field": "visibilityESS", "value": DEFAULT_ESS_VISIBILITY, "reason": "User-authorized create default, validated on the selected target", "source_ref": ess_default["source_ref"]})
    elif not isinstance(ess, str) or len(ess) > 30:
        raise ValueError("Invalid self-service selection code; validate against the target lookup.")
    return result, changes


def person_criterion(person, *, role):
    if role not in {"managerCriteria", "participantCriteria"}:
        raise ValueError("Select the manager or participant role explicitly.")
    ref = person_resolution.normalize_reference(person)
    return {"person": ref, "role": role}


def resolved_criterion(person, *, role):
    if role not in {"managerCriteria", "participantCriteria"}:
        raise ValueError("Invalid criterion role.")
    identity = person_resolution.identifier(person.get("PersonId"))
    if len(identity) > 18:
        raise ValueError("Person ID exceeds supported precision.")
    return {"sourceId": identity, "sourceType": "ORA_PERSON", "RestAction": "POST"}


def validate_report_name(value):
    """Preserve the supplied Analysis reportName; no lookup or ID conversion."""
    if (not isinstance(value, str) or not value.strip()
            or any(unicodedata.category(character) in {"Cc", "Zl", "Zp"} for character in value)):
        raise ValueError("Analysis Rule Details must contain one nonblank report name without control characters.")
    if len(value) > 255:
        raise ValueError("Analysis report name exceeds the documented reportName precision of 255 characters.")
    return value


def prepare_intake_children(intake, resolved_members, *, target, filtered_list_evidence=None):
    """Prepare resolved people and exact Analysis report names, without writes.

    The selected workflow performs each person_lookup separately, then supplies
    row_ref -> {target, input, result} evidence. No list attachment or list source
    type is emitted. Analysis criteria use reportName directly, without person
    resolution or a fabricated sourceId. Any missing, unresolved, mismatched or
    duplicate criterion blocks the whole conversion.
    """
    if (not isinstance(intake, dict) or not isinstance(intake.get("roots"), list)
            or not intake["roots"] or not isinstance(intake.get("members"), list)
            or not isinstance(resolved_members, dict)
            or not isinstance(target, dict)
            or any(not isinstance(target.get(field), str) or not target[field].strip()
                   for field in ("origin", "environment"))):
        raise ValueError("Supply parsed intake, per-member resolution evidence and the selected target.")
    outstanding = intake.get("unresolved_participant_criteria", [])
    list_children = []
    if not isinstance(outstanding, list) or (outstanding and filtered_list_evidence is None):
        raise ValueError("Resolve every remaining participant rule or unclassified Person input before preparing children.")
    if filtered_list_evidence is not None:
        from filtered_list_lookup import prepare_children
        list_children = prepare_children(intake, filtered_list_evidence, target=target)
    root_refs, seen, inputs = set(), set(), []
    for root in intake["roots"]:
        if (not isinstance(root, dict) or not isinstance(root.get("row_ref"), str)
                or not root["row_ref"] or root["row_ref"] in root_refs):
            raise ValueError("Intake requires distinct group row references.")
        root_refs.add(root["row_ref"])
    for member in intake["members"]:
        if (not isinstance(member, dict) or not isinstance(member.get("row_ref"), str)
                or not member["row_ref"] or member["row_ref"] in seen | root_refs
                or not isinstance(member.get("parent_ref"), str)
                or member.get("parent_ref") not in root_refs
                or not isinstance(member.get("role"), str)
                or member.get("role") not in {"managerCriteria", "participantCriteria"}):
            raise ValueError("Every member requires a distinct row reference, intended group and explicit role.")
        seen.add(member["row_ref"])
        raw_person = member.get("person")
        if isinstance(raw_person, dict) and "alternatives" in raw_person:
            if member["role"] != "managerCriteria":
                raise ValueError("Ordered alternatives are supported only for managers.")
            normalized_person = person_resolution.normalize_manager_references(raw_person)
        else:
            normalized_person = person_resolution.normalize_reference(raw_person)
        inputs.append((member, normalized_person))
    if set(resolved_members) != seen:
        raise ValueError("Resolution evidence must cover every member exactly once, with no stale or extra row references.")

    analyses, report_identities = intake.get("analysis_criteria", []), set()
    if not isinstance(analyses, list):
        raise ValueError("Analysis criteria must be a list of typed participant report-name records.")
    for criterion in analyses:
        provenance = criterion.get("provenance") if isinstance(criterion, dict) else None
        row = provenance.get("row") if isinstance(provenance, dict) else None
        location = f"Members row {row}: " if type(row) is int and row > 0 else ""
        if (not isinstance(criterion, dict) or not isinstance(criterion.get("row_ref"), str)
                or not criterion["row_ref"] or criterion["row_ref"] in seen | root_refs
                or not isinstance(criterion.get("parent_ref"), str)
                or criterion["parent_ref"] not in root_refs
                or criterion.get("role") != "participantCriteria"
                or criterion.get("sourceType") != "ORA_ANALYSIS"
                or "sourceId" in criterion):
            raise ValueError(location + "Every Analysis criterion requires a distinct row reference, intended group, participant role and ORA_ANALYSIS report name without sourceId.")
        seen.add(criterion["row_ref"])
        try:
            report_name = validate_report_name(criterion.get("reportName"))
        except ValueError as error:
            raise ValueError(location + str(error)) from error
        identity = (criterion["parent_ref"], report_name)
        if identity in report_identities:
            raise ValueError(location + "Duplicate exact Analysis report name within one group; correct the duplicate entries before preparation.")
        report_identities.add(identity)

    children, identities = [], {}
    for member, person_input in inputs:
        evidence = resolved_members[member["row_ref"]]
        if (not isinstance(evidence, dict) or evidence.get("target") != target
                or evidence.get("input") != person_input):
            raise ValueError("Member resolution evidence must match the selected target and exact person input.")
        result = evidence.get("result")
        if (not isinstance(result, dict) or result.get("status") != "resolved"
                or not isinstance(result.get("person"), dict)):
            raise ValueError("Every member must resolve uniquely; correct failed lookups or finish candidate selection before preparation.")
        person = result["person"]
        # Prevent accidental association of one entry's successful result with
        # another entry. Partial-name results rely on the workflow's explicit
        # candidate selection and fresh ID verification.
        if "alternatives" in person_input:
            refs = person_input["alternatives"]
            attempts = result.get("lookup_attempts")
            if not isinstance(attempts, list) or not 1 <= len(attempts) <= len(refs):
                raise ValueError("Manager resolution requires ordered lookup attempt evidence.")
            expected = [{"kind": ref["kind"], "status": "no_match"} for ref in refs[:len(attempts)-1]]
            expected.append({"kind": refs[len(attempts)-1]["kind"], "status": "resolved"})
            if attempts != expected:
                raise ValueError("Manager fallback must advance only on no match and stop at the first resolved identifier.")
            person_input = refs[len(attempts)-1]
        if person_input["kind"] != "partial_name":
            person_resolution.resolve_exact(person_input, [person], complete=True)
        values = resolved_criterion(person, role=member["role"])
        identity = (member["parent_ref"], member["role"], int(values["sourceId"]))
        if identity in identities:
            raise ValueError("Two input entries resolve to the same person in the same group and role; correct the duplicate entries before preparation.")
        identities[identity] = member["row_ref"]
        children.append({"row_ref": member["row_ref"], "parent_ref": member["parent_ref"],
                         "section": member["role"], "values": values})
    children.extend({"row_ref": criterion["row_ref"], "parent_ref": criterion["parent_ref"],
                     "section": "participantCriteria", "values": {
                         "RestAction": "POST", "sourceType": "ORA_ANALYSIS", "reportName": criterion["reportName"]}}
                    for criterion in analyses)
    for child in list_children:
        if child["row_ref"] in seen | root_refs:
            raise ValueError("Every filtered-list criterion requires a distinct row reference.")
        seen.add(child["row_ref"])
    children.extend(list_children)
    return {"status": "member_sources_prepared", "children": children,
            "member_count": len(inputs), "analysis_criterion_count": len(analyses), "criterion_count": len(children),
            "submission_approved": False, "createReady": False}


def prepare_groups(roots, children, *, ess_default=None, target=None, participant_decisions=None, attachment_sections=(), current_user_person=None):
    """Include the verified logged-in creator alongside explicit create managers.

    current_user_person contains target, username, person, validated, source_ref
    and checked_at from the active authenticated workflow and person resolver.
    No identity is inferred from local accounts or token claims.
    """
    if not isinstance(roots, list) or not roots:
        raise ValueError("Supply at least one group root row.")
    normalized, changes = [], []
    processing_start = datetime.now(timezone.utc)
    for row in roots:
        if not isinstance(row, dict) or set(row) != {"row_ref", "values"}:
            raise ValueError("Root rows require row_ref and values.")
        values, defaults = apply_visibility(row["values"], ess_default=ess_default, target=target)
        values, processing_defaults = apply_processing_start(values, now=processing_start)
        defaults.extend(processing_defaults)
        normalized.append({"row_ref": row["row_ref"], "values": values})
        changes.extend({"row_ref": row["row_ref"], **change} for change in defaults)
    plans = split_parents(normalized, children, root_section="learningOrganizations",
                          child_sections={"managerCriteria", "participantCriteria", *attachment_sections})
    for plan in plans:
        parent = plan["sections"]["learningOrganizations"][0]
        if parent.get("RestAction") == "PATCH":
            for manager in plan["sections"].get("managerCriteria", []):
                if (manager.get("RestAction") == "DELETE" or manager.get("RestAction") == "PATCH"
                        and set(manager) - {"RestAction", "criteriaId", "learningOrganizationId", "title"}):
                    raise ValueError("Manager replacement/removal requires the manager-maintenance plan and fresh last-manager validation; do not serialize it into a generic load.")
    decisions = participant_decisions or {}
    if not isinstance(decisions, dict) or set(decisions) - {row["row_ref"] for row in roots}:
        raise ValueError("Participant decisions must identify roots in this proposal.")
    choices = []
    for plan in plans:
        choice = participant_choice(plan["root_ref"], plan["sections"]["learningOrganizations"][0]["RestAction"],
                                    len(plan["sections"].get("participantCriteria", [])), decisions.get(plan["root_ref"]))
        choices.append(choice)
        if choice["status"] in {"decision_required", "participants_required", "cancelled"}:
            raise ValueError(f"Group {plan['root_ref']}: {choice['status']}. Add participants, explicitly choose create_without_participants, or cancel; preserve the partial proposal.")
    creating = [plan for plan in plans if plan["sections"]["learningOrganizations"][0]["RestAction"] == "POST"]
    for plan in creating:
        if any(record.get("RestAction") != "POST"
               for section in ("managerCriteria", "participantCriteria")
               for record in plan["sections"].get(section, [])):
            raise ValueError("New-group manager and participant criteria require RestAction POST.")
        evidence = current_user_person or {}
        if (not isinstance(evidence, dict) or not target or evidence.get("target") != target
                or evidence.get("validated") is not True or not evidence.get("source_ref")
                or not evidence.get("checked_at") or not isinstance(evidence.get("person"), dict)
                or not isinstance(evidence.get("username"), str) or not evidence["username"].strip()):
            raise ValueError(f"New group {plan['root_ref']!r} requires at least one resolved managerCriteria row: "
                             "resolve the logged-in Fusion user through the active authenticated workflow "
                             "and supply verified current_user_person evidence.")
        criterion = resolved_criterion(evidence["person"], role="managerCriteria")
        manager_rows = plan["sections"].setdefault("managerCriteria", [])
        if not any(m.get("sourceType") == "ORA_PERSON" and
                   str(int(m["sourceId"])) == str(int(criterion["sourceId"]))
                   for m in manager_rows if isinstance(m.get("sourceId"), str) and m["sourceId"].isdecimal()):
            manager_rows.append(criterion)
        changes.append({"row_ref": plan["root_ref"], "section": "managerCriteria",
                        "field": "sourceId", "value": criterion["sourceId"],
                        "source_ref": evidence["source_ref"], "reason": "Defaulted to verified logged-in creator"})
        managers = plan["sections"].get("managerCriteria", [])
        for manager in managers:
            if any(not isinstance(manager.get(field), str) or not manager[field].strip()
                   or manager[field] != manager[field].strip()
                   or any(ord(c) < 32 for c in manager[field]) for field in ("sourceType", "sourceId")):
                raise ValueError("New-group managers require resolved sourceType/sourceId criteria with RestAction POST.")
            if manager["sourceType"] == "ORA_PERSON":
                person_resolution.identifier(manager["sourceId"])
        if not managers:
            raise ValueError(f"New group {plan['root_ref']!r} requires at least one resolved managerCriteria row.")
    # Ownership was established by explicit parent_ref in split_parents. Derive
    # each child's owning title after manager validation.
    for plan in plans:
        sections = plan["sections"]
        parent = sections["learningOrganizations"][0]
        child_sections = [(section, sections.get(section, []))
                          for section in ("managerCriteria", "participantCriteria")]
        if not any(records for _, records in child_sections):
            continue
        if parent["RestAction"] == "PATCH" and "title" not in parent:
            # Existing-parent ID-based changes do not invent a title.
            continue
        title = parent.get("title")
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Groups with child criteria require a nonblank parent title for title linkage.")
        for section, records in child_sections:
            for record_index, record in enumerate(records, 1):
                supplied = record.get("title")
                if supplied is None or isinstance(supplied, str) and not supplied.strip():
                    record["title"] = title
                    changes.append({"row_ref": plan["root_ref"], "section": section,
                                    "record_index": record_index, "field": "title", "value": title,
                                    "source_field": "learningOrganizations.title",
                                    "reason": "Copied exact owning parent title for loader linkage"})
                elif not isinstance(supplied, str) or supplied != title:
                    raise ValueError("A child criterion title conflicts with its owning parent title.")
    # Local preparation identities never become Oracle keys or payload columns.
    return {"status": "prepared_sources", "groups": plans, "defaults": changes,
            "participant_choices": choices,
            "split_confirmation_required": False, "submission_approved": False}


def _apply_import_key_linkage(prepared, schema):
    """Use the registered parent user key when the live schema declares it."""
    key = "LearningOrganizationImportKey"
    fields = {section.discriminator: set(section.attribute_names) for section in schema.sections}
    if key not in fields.get("learningOrganizations", set()):
        return  # Older registrations retain their verified title linkage.
    root_mappings = [a for a in schema.attributes.get("learningOrganizations", ())
                     if isinstance(a, dict) and a.get("AttributeName") in
                     {"learningOrganizationId", "learningOrganizationItemKey"}
                     and a.get("AttributeMapKeyReferenceType") == "LOCAL"
                     and key in [v.strip() for v in str(a.get("UserKeyAttrNames", "")).split(",")]]
    if len(root_mappings) != 1:
        raise ValueError("Live root metadata must declare LearningOrganizationImportKey as its user key.")
    parent_key = root_mappings[0]["AttributeName"]
    seen_keys = set()
    for plan in prepared["groups"]:
        sections = plan["sections"]
        parent = sections["learningOrganizations"][0]
        if parent["RestAction"] != "POST":
            continue  # Existing-parent changes keep their ID-based route.
        value = parent.get(key)
        if value is None or isinstance(value, str) and not value.strip():
            value = "FSCR-" + uuid.uuid4().hex
            parent[key] = value
        if not isinstance(value, str) or not value.strip() or value != value.strip():
            raise ValueError("LearningOrganizationImportKey must be nonblank text without surrounding spaces.")
        if value in seen_keys:
            raise ValueError("Different new groups must use distinct LearningOrganizationImportKey values.")
        seen_keys.add(value)
        for section in ("managerCriteria", "participantCriteria"):
            rows = sections.get(section, [])
            if not rows:
                continue
            attributes = schema.attributes.get(section, ())
            mappings = [a for a in attributes if isinstance(a, dict)
                        and a.get("AttributeName") == parent_key
                        and a.get("AttributeMapKeyReferenceType") == "PARENT"
                        and key in [v.strip() for v in str(a.get("UserKeyAttrNames", "")).split(",")]]
            if key not in fields.get(section, set()) or len(mappings) != 1:
                raise ValueError(f"Live {section} metadata must declare LearningOrganizationImportKey as the parent reference key.")
            for row in rows:
                supplied = row.get(key)
                if supplied is not None and supplied != "" and supplied != value:
                    raise ValueError("A child LearningOrganizationImportKey conflicts with its owning parent.")
                row[key] = value
                if "title" not in fields[section]:
                    row.pop("title", None)
        prepared["defaults"].append({"row_ref": plan["root_ref"], "field": key,
                                     "value": value, "reason": "Registered parent-child import-key linkage"})


def prepare_group_workbooks(roots, children, schema, output_dir, *,
                            ess_default=None, target=None, dry_run=False, participant_decisions=None,
                            title_evidence=None, title_reader=None, deferred_bindings=None, current_user_person=None):
    """Offline preparation adapter, called with core's live-derived schema.

    All references and duplicate decisions must be resolved by the task workflow
    first. The returned manifest is not schema validation, a Task Hook preview,
    or an approval envelope. Each workbook enters core.data-loader separately.
    """
    if schema.discriminator != "learningOrganizations":
        raise ValueError("Use the registered learningOrganizations loader schema.")
    from user_group_person_attachment import validate_children
    attachment_sections = validate_children(children, schema, deferred_bindings=deferred_bindings, target=target)
    prepared = prepare_groups(roots, children, ess_default=ess_default, target=target,
                              participant_decisions=participant_decisions, attachment_sections=attachment_sections,
                              current_user_person=current_user_person)
    _apply_import_key_linkage(prepared, schema)
    if title_evidence is None:
        from user_group_title_lookup import check_titles, SharedTitleReads
        title_evidence = check_titles(roots, target, title_reader if title_reader is not None else SharedTitleReads(target))
    title_uniqueness(roots, target, title_evidence)
    manifest = prepare_workbooks(prepared["groups"], schema, output_dir, dry_run=dry_run)
    return {**manifest, "defaults": prepared["defaults"], "participant_choices": prepared["participant_choices"],
            "split_confirmation_required": False}
