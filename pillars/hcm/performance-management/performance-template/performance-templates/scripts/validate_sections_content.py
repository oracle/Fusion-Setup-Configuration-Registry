#!/usr/bin/env python3
"""Offline Sections/Content edit gates; consumes declared reads, never imports."""

import argparse
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path


DOCUMENT_LOCKED = set("""
EnableSectionCommentsFlag SectionRatingModelId CalculationRuleCode FastFormulaId
DecimalPlaces RoundingRuleCode MappingMethodCode CalculationMappingCode
UseSectionWeightsForCalculationFlag RateSectionFlag WeightSectionFlag SectionWeight
SectionMinimumWeight EnableItemsFlag EnableItemCommentsFlag RateItemFlag RatingTypeCode
UseSecrtgForPerfrtgFlag PerfRatingModelId ItemCalculationCode ShowTargetProfLevelFlag
ShowTargetPerfRtgFlag ShowSectionWeightFlag ShowSectionMinimumWeightFlag ShowMandatoryFlag
UseProfileFlag ProfileTypeId UseSpecificProfileFlag ProfileId UseSpecificContentItemFlag
UseWorkerGoalsFlag IncludeFutureItemsFlag ExcludeInactiveItemsFlag UseWritingAssistantFlag
IncludeQstnrScoringFlag IncludeQstnrScoreOsFlag
""".split())
ROLE_DOCUMENT_LOCKED = {"UpdateProfileFlag", "QualifierId", "QualifierSetId",
                        "PersonProfileTypeId", "ChildItemCommentsRequiredCode", "PcpnEnterWkrCmtsFlag"}
ROLE_ESS_LOCKED = set("""
ItemRatingsRequiredCode ItemCommentsRequiredCode SectionRatingsRequiredCode
SectionCommentsRequiredCode ShareRatingsFlag ShareCommentsFlag ViewPcpnNameFlag
ViewPcpnRoleFlag AllowNotRatedItemFlag ViewMgrQstnrFlag ViewWrkQstnrFlag ViewPcpnQstnrFlag
ViewMgrQstnrScoresCode ViewWkrQstnrScoresCode ViewPcpnQstnrScoresCode ViewOwnQstnrScoresCode
""".split())
GOAL_TYPES = {"GOAL", "ORA_DEVGOAL"}


def flag(value):
    if value is True or value in ("Y", "true"):
        return True
    if value is False or value in ("N", "false"):
        return False
    return None


def section_type(value):
    return "GOAL" if value == "GOALS" else value


def comparable(field, value):
    if field.endswith("Flag") and flag(value) is not None:
        return flag(value)
    if field.endswith("Id") and value is not None:
        return str(value)
    if field == "SectionTypeCode":
        return section_type(value)
    if field in {"SequenceNumber", "Weight", "MinimumWeight", "SectionWeight", "SectionMinimumWeight"}:
        try:
            number = Decimal(str(value))
            if number.is_finite():
                return number
        except InvalidOperation:
            pass
    return value


def weight_issues(values, minimum="MinimumWeight", weight="Weight", item=True):
    """Populated weights are finite, in [0,100], ordered; item scale <= 2."""
    numbers, issues = {}, []
    for field in (minimum, weight):
        if values.get(field) in (None, ""):
            continue
        try:
            number = Decimal(str(values[field]))
            if not number.is_finite():
                raise InvalidOperation
        except (InvalidOperation, ValueError):
            issues.append((field, "must be a finite number"))
            continue
        numbers[field] = number
        if not 0 <= number <= 100:
            issues.append((field, "must be between 0 and 100"))
        digits = list(number.as_tuple().digits)
        exponent = number.as_tuple().exponent
        while digits and digits[-1] == 0:
            digits.pop()
            exponent += 1
        if item and digits and exponent < -2:
            issues.append((field, "must have at most two fractional digits"))
    if minimum in numbers and weight in numbers and numbers[minimum] > numbers[weight]:
        issues.append((weight, f"must be greater than or equal to {minimum}"))
    return issues


def sequence_issue(value):
    try:
        number = Decimal(str(value))
        if number.is_finite() and number >= 0:
            return None
    except (InvalidOperation, ValueError):
        pass
    return "SequenceNumber must be a finite nonnegative number"


def same_collection(before, after, identity):
    """Compare membership and supplied row fields, independent of envelope/order."""
    def unpack(value):
        if isinstance(value, dict):
            if "hasMore" in value and flag(value["hasMore"]) is not False:
                return None
            value = value.get("items")
        if not isinstance(value, list) or any(not isinstance(row, dict) or row.get(identity) in (None, "") for row in value):
            return None
        result = {str(row[identity]): row for row in value}
        return result if len(result) == len(value) else None
    old, new = unpack(before), unpack(after)
    if old is None or new is None or old.keys() != new.keys():
        return False
    return all(all(field in old[key] and comparable(field, value) == comparable(field, old[key][field])
                   for field, value in row.items()) for key, row in new.items())


class Preflight:
    def __init__(self, spec):
        self.spec = spec
        self.issues, self.impacts = [], []

    def issue(self, code, field, message):
        item = {"code": code, "field": field, "message": message}
        if item not in self.issues:
            self.issues.append(item)

    def require(self, value, field, message):
        if flag(value) is None:
            self.issue("NEEDS_VERIFICATION", field, "Missing verified evidence: " + message)
        elif flag(value) is False:
            self.issue("NOT_ALLOWED", field, message)

    def collection(self, owner, key, path):
        value = owner.get(key)
        if isinstance(value, dict):
            if "hasMore" in value and flag(value["hasMore"]) is not False:
                self.issue("NEEDS_VERIFICATION", path, "Finish reading every page before preflight.")
                return None
            value = value.get("items")
        if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
            self.issue("NEEDS_VERIFICATION", path, "Read the complete collection; missing is not empty.")
            return None
        return value

    def rows(self, old_owner, new_owner, child, identity, path, existing=True):
        """Supplied collections contain all members; existing rows can be patches."""
        before = self.collection(old_owner, child, path) if existing else []
        after = self.collection(new_owner, child, path)
        if before is None or after is None:
            return []
        old = {}
        for row in before:
            if row.get(identity) in (None, "") or str(row[identity]) in old:
                self.issue("NEEDS_VERIFICATION", path, "Current rows require unique verified identities.")
                return []
            old[str(row[identity])] = row
        seen, result = set(), []
        for index, patch in enumerate(after):
            key = str(patch[identity]) if patch.get(identity) not in (None, "") else f"new:{index}"
            if key in seen:
                self.issue("DUPLICATE", path, "A child identity is supplied more than once.")
            seen.add(key)
            previous = old.get(key)
            if patch.get(identity) not in (None, "") and previous is None:
                self.issue("NEEDS_VERIFICATION", f"{path}[{index}]", "Supplied existing identity is absent from the current parent; new rows must omit generated IDs.")
                continue
            changed = {field for field, value in patch.items() if previous is None or field not in previous
                       or comparable(field, value) != comparable(field, previous[field])}
            if previous is not None:
                for child_field, child_id in (("items", "ItemId"), ("roleActions", "TmplRoleActionId")):
                    if child_field in changed and same_collection(previous.get(child_field), patch[child_field], child_id):
                        changed.remove(child_field)
            if previous is not None:
                for field in changed - {"items", "roleActions"}:
                    if field not in previous:
                        self.issue("NEEDS_VERIFICATION", f"{path}[{index}].{field}", "Read the current value before evaluating this change.")
            for field in changed:
                if field.endswith("Flag") and patch[field] is not None and flag(patch[field]) is None:
                    self.issue("INPUT", f"{path}[{index}].{field}", "Expected a boolean or Y/N.")
            result.append((f"{path}[{index}]", key, previous, {**(previous or {}), **patch}, changed))
        if old.keys() - seen:
            self.issue("UNSUPPORTED", path, "Removing rows requires a supported deletion workflow; FSM omission is not deletion.")
        return result

    def documents(self):
        if not self.update:
            return False
        value = flag(self.current.get("DocumentExistsFlag"))
        if value is None:
            self.issue("NEEDS_VERIFICATION", "DocumentExistsFlag", "Read whether performance documents exist.")
        return value

    def structural_lock(self, path):
        if not self.update:
            return
        periods = self.collection(self.current, "periods", "periods")
        if self.documents() or periods:
            self.issue("NOT_ALLOWED", path, "Existing document periods or performance documents lock section identity and role membership.")

    def ess_lock(self, path):
        if not self.update:
            return
        if "ESSRequestStatus" not in self.current:
            self.issue("NEEDS_VERIFICATION", path, "Read the template update job status.")
        elif self.current["ESSRequestStatus"] in ("INPROG", "ERROR"):
            self.issue("NOT_ALLOWED", path, "This field is locked while the template update job is INPROG or ERROR; complete or resolve that job first.")

    def evidence(self, collection, identity, value, path):
        rows = self.collection(self.context, collection, "context." + collection)
        matches = [row for row in rows or [] if value is not None and str(row.get(identity)) == str(value)]
        if len(matches) != 1:
            self.issue("NEEDS_VERIFICATION", path, "Resolve exactly one matching " + collection + " record through its declared lookup.")
            return {}
        return matches[0]

    def role_actions(self, old, section, path):
        roles = self.collection(self.effective, "roles", "roles")
        actions = self.rows(old or {}, section, "roleActions", "TmplRoleActionId", path + ".roleActions", old is not None)
        if not actions and self.collection(section, "roleActions", path + ".roleActions") == []:
            self.issue("NOT_ALLOWED", path, "Every section requires at least one template role action.")
        seen_roles, kinds = set(), set()
        for loc, _, previous, row, changed in actions:
            # New graph rows do not yet have generated template-role IDs.
            role_key = "TmplRoleId" if row.get("TmplRoleId") is not None else "RoleId"
            selected = [r for r in roles or [] if row.get(role_key) is not None and str(r.get(role_key)) == str(row[role_key])]
            if roles is not None and len(selected) != 1:
                self.issue("NOT_ALLOWED", loc, "Select a role already present in this template; new roles must be resolved in the same graph.")
            kind = selected[0].get("RoleTypeCode") if len(selected) == 1 else None
            if kind is None:
                self.issue("NEEDS_VERIFICATION", loc, "Read the selected template role type.")
            elif row.get("RoleTypeCode", kind) != kind:
                self.issue("INPUT", loc, "Role type differs from the selected template role.")
            if len(selected) == 1 and row.get("RoleId") is not None and str(row["RoleId"]) != str(selected[0].get("RoleId")):
                self.issue("INPUT", loc, "RoleId differs from the selected template role.")
            kinds.add(kind)
            role_identity = str(selected[0].get("RoleId", selected[0].get("TmplRoleId"))) if len(selected) == 1 else (role_key, str(row.get(role_key)))
            if role_identity in seen_roles:
                self.issue("DUPLICATE", loc, "This role already has an action in the section.")
            seen_roles.add(role_identity)
            if not changed:
                continue
            if previous is None or changed & {"TmplRoleId", "RoleId", "RoleTypeCode"}:
                self.structural_lock(loc)
            if changed & ROLE_DOCUMENT_LOCKED and self.documents():
                self.issue("NOT_ALLOWED", loc, "Performance documents already exist; profile, qualifier and child-comment settings are locked.")
            if changed & ROLE_ESS_LOCKED:
                self.ess_lock(loc)
                if self.documents():
                    self.impacts.append("Role-action changes can affect existing documents; disclose background processing in the existing Data Loader workflow.")
            for required, enabled in (("SectionRatingsRequiredCode", "RateSectionFlag"), ("ItemRatingsRequiredCode", "RateItemFlag"),
                                      ("SectionCommentsRequiredCode", "EnableSectionCommentsFlag"), ("ItemCommentsRequiredCode", "EnableItemCommentsFlag")):
                if required in changed and row.get(required) not in (None, "NOT_ALLOWED"):
                    # UI role initialization retains this default even when section comments are disabled.
                    section_comments_default = (required == "SectionCommentsRequiredCode"
                                                and row[required] == "OPTIONAL_WITH_WARNING"
                                                and section_type(section.get("SectionTypeCode")) in
                                                {"OS", "GOAL", "ORA_DEVGOAL", "REG", "ORA_DYNAMIC_SKILLS"})
                    if not section_comments_default and section_type(section.get("SectionTypeCode")) not in {"WFF", "MFF", "QUESTIONNAIRE"}:
                        self.require(section.get(enabled), loc + "." + required, "The corresponding section rating/comment option must be enabled.")
                    if required == "SectionRatingsRequiredCode" and flag(self.effective.get("UseCalculatedRatingsOnlyFlag")) is True:
                        self.issue("NOT_ALLOWED", loc, "Calculated-only mode requires section ratings to be NOT_ALLOWED.")
                    if required == "ItemRatingsRequiredCode" and section_type(section.get("SectionTypeCode")) == "ORA_DYNAMIC_SKILLS" and kind == "PARTICIPANT":
                        self.issue("NOT_ALLOWED", loc, "Participants cannot rate Dynamic Skills items.")
            def available(enabled, required):
                if flag(section.get(enabled)) is False or row.get(required) == "NOT_ALLOWED":
                    return False
                return True if flag(section.get(enabled)) is True and row.get(required) is not None else None
            rating = [available("RateSectionFlag", "SectionRatingsRequiredCode"), available("RateItemFlag", "ItemRatingsRequiredCode")]
            comments = [available("EnableSectionCommentsFlag", "SectionCommentsRequiredCode"), available("EnableItemCommentsFlag", "ItemCommentsRequiredCode")]
            if section_type(section.get("SectionTypeCode")) in {"WFF", "MFF"}:
                comments = [None if row.get("SectionCommentsRequiredCode") is None else row["SectionCommentsRequiredCode"] != "NOT_ALLOWED"]
            for field, paths in (("ShareRatingsFlag", rating), ("ShareCommentsFlag", comments), ("UpdateProfileFlag", rating)):
                if field not in changed or flag(row.get(field)) is not True:
                    continue
                if field in {"ShareRatingsFlag", "UpdateProfileFlag"}:
                    calculated = flag(self.effective.get("UseCalculatedRatingsOnlyFlag"))
                    if calculated is True:
                        continue
                    if calculated is None:
                        self.issue("NEEDS_VERIFICATION", loc + "." + field, "Read calculated-only mode before evaluating rating dependencies.")
                        continue
                    if field == "UpdateProfileFlag" and section_type(section.get("SectionTypeCode")) not in {"REG", "ORA_DYNAMIC_SKILLS"}:
                        paths = rating[:1]
                valid = True if True in paths else None if None in paths else False
                self.require(valid, loc + "." + field, "The role has no usable rating/comment path for this setting.")
            if kind == "WORKER":
                for field, paths in (("ShareRatingsFlag", rating), ("ShareCommentsFlag", comments)):
                    if field in changed and flag(row.get(field)) is False and (True in paths or (field == "ShareRatingsFlag" and flag(self.effective.get("UseCalculatedRatingsOnlyFlag")) is True)):
                        self.issue("NOT_ALLOWED", loc + "." + field, "Worker sharing is derived from the enabled rating/comment paths; it is not independently editable.")
            if "UpdateProfileFlag" in changed and flag(row.get("UpdateProfileFlag")) is True:
                kind_section = section_type(section.get("SectionTypeCode"))
                if kind == "PARTICIPANT" or kind_section not in {"REG", "ORA_DYNAMIC_SKILLS", "OS", *GOAL_TYPES}:
                    self.issue("NOT_ALLOWED", loc, "Profile updating is unavailable for this role/section type.")
                elif kind == "WORKER" and kind_section != "ORA_DYNAMIC_SKILLS":
                    if "ProfileTypeId" not in section:
                        self.issue("NEEDS_VERIFICATION", loc, "Read the section profile type before enabling Worker profile updates.")
                    elif str(section["ProfileTypeId"]) != "1":
                        self.issue("NOT_ALLOWED", loc, "Worker profile updates require the Person profile type.")
            if changed & {"QualifierId", "QualifierSetId"} and row.get("QualifierId") is not None:
                qualifier = self.evidence("qualifiers", "QualifierId", row["QualifierId"], loc)
                if qualifier and str(qualifier.get("QualifierSetId")) != str(row.get("QualifierSetId")):
                    self.issue("NOT_ALLOWED", loc, "Qualifier must belong to the resolved section-specific qualifier set.")
        if section_type(section.get("SectionTypeCode")) == "QUESTIONNAIRE" and roles is not None and None not in kinds and "WORKER" not in kinds:
            self.issue("NOT_ALLOWED", path, "A Questionnaire section requires Worker access.")

    def content(self, old, section, path, key):
        rows = self.rows(old or {}, section, "items", "ItemId", path + ".items", old is not None)
        changed_rows = [r for r in rows if r[-1]]
        if not changed_rows:
            return
        self.require(section.get("UseSpecificContentItemFlag"), path + ".items", "Enable specific content items on the section before editing its content.")
        self.require(section.get("EnableItemsFlag"), path + ".items", "Items must be enabled on the section.")
        action = self.context.get("content_actions", {}).get(key, "manual")
        if action not in {"manual", "copy_section", "copy_profile"}:
            self.issue("INPUT", path, "Unknown content operation.")
        if action == "copy_profile" and section_type(section.get("SectionTypeCode")) != "REG":
            self.issue("NOT_ALLOWED", path, "Copy from Profile is available only for competency sections.")
        if section_type(section.get("SectionTypeCode")) in GOAL_TYPES and (any(r[2] is None for r in changed_rows) or action == "copy_section"):
            self.require(self.context.get("profiles", {}).get("HRG_USE_GOAL_MANAGEMENT"), path, "Goal Management must be enabled to add or copy goal content; this is not a blanket lock on existing-item edits.")
        seen = set()
        for loc, _, previous, row, changed in rows:
            identity = row.get("ContentItemId")
            if identity is None:
                self.issue("NEEDS_VERIFICATION", loc, "Resolve the content item identity.")
            elif str(identity) in seen:
                self.issue("DUPLICATE", loc, "Content item already exists in this section.")
            seen.add(str(identity))
            if not changed:
                continue
            for field, message in weight_issues(row):
                if changed & {"Weight", "MinimumWeight"}:
                    self.issue("INPUT_VALIDATION", loc + "." + field, message)
            for field, parent in (("Weight", "ShowSectionWeightFlag"), ("MinimumWeight", "ShowSectionMinimumWeightFlag"),
                                  ("MandatoryFlag", "ShowMandatoryFlag"), ("TargetPerformanceRatingId", "ShowTargetPerfRtgFlag"),
                                  ("TargetProficiencyRatingId", "ShowTargetProfLevelFlag")):
                if field in changed and row.get(field) is not None and row.get(field) != "" and row.get(field) is not False:
                    if field.endswith("Flag") and flag(row[field]) is False:
                        continue
                    self.require(section.get(parent), loc + "." + field, "Enable the corresponding section option before changing this item field.")
            if "PerfRatingModelId" in changed and row.get("PerfRatingModelId") is not None:
                self.require(section.get("RateItemFlag"), loc + ".PerfRatingModelId", "Item rating must be enabled.")
                if "RatingTypeCode" not in section:
                    self.issue("NEEDS_VERIFICATION", loc, "Read the section item rating type before changing its performance model.")
                elif section["RatingTypeCode"] not in {"PER", "PAP"}:
                    self.issue("NOT_ALLOWED", loc, "A performance model requires performance or performance-and-proficiency item rating.")
            if changed & {"ContentItemId", "ProfRatingModelId"}:
                item = self.evidence("content_items", "ContentItemId", identity, loc)
                if item and "RatingModelId" not in item:
                    self.issue("NEEDS_VERIFICATION", loc, "Read the content item's inherited proficiency rating model.")
                elif item and comparable("Id", row.get("ProfRatingModelId")) != comparable("Id", item.get("RatingModelId")):
                    self.issue("NOT_ALLOWED", loc, "Proficiency rating model is inherited from the selected content item; it cannot be overridden.")
            for target, model in (("TargetPerformanceRatingId", "PerfRatingModelId"), ("TargetProficiencyRatingId", "ProfRatingModelId")):
                if changed & {target, model, "ContentItemId"} and row.get(target) is not None:
                    level = self.evidence("rating_levels", "RatingLevelId", row[target], loc)
                    if level and (not row.get(model) or str(level.get("RatingModelId")) != str(row[model])):
                        self.issue("NOT_ALLOWED", loc + "." + target, "Clear or reselect the target rating under the effective rating model.")

    def run(self):
        if not isinstance(self.spec, dict) or self.spec.get("operation") not in {"create", "update"}:
            self.issue("INPUT", "operation", "Use create or update; deletion requires a supported workflow.")
            return self.result(False)
        self.current, changes, self.context = (self.spec.get("current", {}), self.spec.get("changes"), self.spec.get("context", {}))
        if not all(isinstance(v, dict) for v in (self.current, changes, self.context)):
            self.issue("INPUT", "input", "current, changes and context must be objects.")
            return self.result(False)
        for key in ("profiles", "section_actions", "content_actions"):
            if not isinstance(self.context.get(key, {}), dict):
                self.issue("INPUT", "context." + key, "Must be an object.")
                return self.result(False)
        self.update = self.spec["operation"] == "update"
        self.effective = {**self.current, **changes}
        if "sections" not in changes:
            return self.result(False)
        if self.update and not self.current.get("TemplateDefnId"):
            self.issue("NEEDS_VERIFICATION", "TemplateDefnId", "Read the exact current template.")
        if not self.update and self.current:
            self.issue("INPUT", "current", "Create must not carry an existing snapshot.")
        sections = self.rows(self.current, changes, "sections", "SectionId", "sections", self.update)
        changed_sections = [r for r in sections if r[-1]]
        if changed_sections:
            permission, access = self.context.get("can_manage"), self.context.get("authenticated_access")
            if flag(access) is False:
                self.require(False, "permission", "Authenticated access to the selected target was denied.")
            elif permission is not None:
                self.require(permission, "permission", "The workflow must verify permission to manage Performance Templates.")
            else:
                self.require(access, "permission", "Verify authenticated access through a fresh declared read in the selected target and session.")
                if flag(access) is True:
                    self.impacts.append("Manage permission is unverified; Fusion enforces write authorization on the approved FSM/Data Loader operation. Do not retry a denied write.")
        for path, key, old, row, changed in sections:
            if not changed:
                continue
            if old is None or changed & {"SectionDefId", "EvaluationTypeCode"}:
                self.structural_lock(path)
            if old is None:
                if not self.effective.get("ProcessFlowId"):
                    self.issue("NOT_ALLOWED", path, "Select a process flow before adding a section.")
                action = self.context.get("section_actions", {}).get(key, "add_existing")
                if action not in {"add_existing", "create_definition"}:
                    self.issue("INPUT", path, "Unknown section operation.")
                if action == "create_definition" and self.update:
                    in_use = flag(self.current.get("InUseFlag"))
                    if in_use is None:
                        self.issue("NEEDS_VERIFICATION", path, "Read InUseFlag before creating a new section definition.")
                    elif in_use:
                        self.issue("NOT_ALLOWED", path, "An in-use template cannot create a new section definition from the Sections tab.")
            if old is None or changed & {"SectionDefId", "SectionTypeCode", "ReferenceSectionId"}:
                definition = self.evidence("section_definitions", "SectionId", row.get("SectionDefId"), path)
                if definition and not definition.get("SectionType"):
                    self.issue("NEEDS_VERIFICATION", path, "Read the selected definition's section type.")
                for field, source in (("SectionTypeCode", "SectionType"), ("ReferenceSectionId", "ReferenceSectionId")):
                    if field not in row and source in definition:
                        row[field] = definition[source]
                    elif (field in changed or "SectionDefId" in changed) and source in definition and comparable(field, row.get(field)) != comparable(field, definition[source]):
                        self.issue("NOT_ALLOWED", path + "." + field, "This value is inherited from the selected section definition.")
                if section_type(definition.get("SectionType")) in GOAL_TYPES:
                    sync, expected = flag(definition.get("EnableSyncFlag")), flag(self.effective.get("EnableSyncFlag"))
                    if sync is None or expected is None:
                        self.issue("NEEDS_VERIFICATION", path, "Read template and goal-section synchronization flags.")
                    elif sync != expected:
                        self.issue("NOT_ALLOWED", path, "Goal-section synchronization must match the template.")
            if old is not None and changed & DOCUMENT_LOCKED and self.documents():
                self.issue("NOT_ALLOWED", path, "Performance documents already exist; requested section configuration is locked: " + ", ".join(sorted(changed & DOCUMENT_LOCKED)))
            if old is not None and changed & {"IncludeQstnrScoringFlag", "IncludeQstnrScoreOsFlag"}:
                for period in self.collection(self.current, "periods", "periods") or []:
                    if self.collection(period, "questionnaires", "periods.questionnaires"):
                        self.issue("NOT_ALLOWED", path, "Questionnaires are already assigned to periods; scoring settings are locked.")
            if "UpdateGoalWeightsFlag" in changed:
                self.ess_lock(path + ".UpdateGoalWeightsFlag")
                if flag(row.get("UpdateGoalWeightsFlag")) is True:
                    # Add Existing copies this flag before sync clears ShowSectionWeightFlag.
                    inherited_sync_goal = (
                        old is None and action == "add_existing"
                        and section_type(definition.get("SectionType")) == "GOAL"
                        and flag(self.effective.get("EnableSyncFlag")) is True
                        and flag(definition.get("EnableSyncFlag")) is True
                        and flag(definition.get("UpdateGoalWeightsFlag")) is True
                        and flag(row.get("ShowSectionWeightFlag")) is False
                    )
                    for field in ("ShowSectionWeightFlag", "UseWorkerGoalsFlag"):
                        if field == "ShowSectionWeightFlag" and inherited_sync_goal:
                            continue
                        self.require(row.get(field), path + ".UpdateGoalWeightsFlag", field + " must be enabled.")
            if "SequenceNumber" in changed:
                error = sequence_issue(row.get("SequenceNumber"))
                if error:
                    self.issue("INPUT_VALIDATION", path + ".SequenceNumber", error)
                if self.documents():
                    self.impacts.append("Section sequence changes can affect existing documents; disclose background processing in the existing Data Loader workflow.")
            if changed & {"SectionWeight", "SectionMinimumWeight"}:
                for field, message in weight_issues(row, "SectionMinimumWeight", "SectionWeight", False):
                    self.issue("INPUT_VALIDATION", path + "." + field, message)
            if "roleActions" in changed or old is None:
                self.role_actions(old, row, path)
            if "items" in changed:
                self.content(old, row, path, key)
        if any(old is None or changed & {"SectionDefId", "SectionTypeCode", "ReferenceSectionId", "EvaluationTypeCode", "SequenceNumber"}
               for _, _, old, _, changed in sections):
            seen, sequences = set(), set()
            for path, _, _, row, _ in sections:
                kind = section_type(row.get("SectionTypeCode"))
                if kind == "GOAL" and flag(self.effective.get("EnableSyncFlag")) is None:
                    self.issue("NEEDS_VERIFICATION", path, "Read template synchronization before checking goal evaluation-type uniqueness.")
                    continue
                discriminator = row.get("ReferenceSectionId") if kind == "REG" else row.get("EvaluationTypeCode") if kind == "GOAL" and flag(self.effective.get("EnableSyncFlag")) is True else "single"
                if kind is None or discriminator is None:
                    self.issue("NEEDS_VERIFICATION", path, "Read section type and applicable reference-section/evaluation-type context for duplicate validation.")
                elif (kind, str(discriminator)) in seen:
                    self.issue("DUPLICATE", path, "Section type/reference-section/evaluation-type combination already exists.")
                seen.add((kind, str(discriminator)))
                if sequence_issue(row.get("SequenceNumber")) is None:
                    sequence = Decimal(str(row["SequenceNumber"]))
                    if sequence in sequences:
                        self.issue("DUPLICATE", path + ".SequenceNumber", "Section sequence must be unique within the template.")
                    sequences.add(sequence)
                else:
                    self.issue("NEEDS_VERIFICATION", path + ".SequenceNumber", "Read all section sequences before assigning a new sequence.")
        return self.result(bool(changed_sections))

    def result(self, changed):
        status = "blocked" if any(i["code"] != "NEEDS_VERIFICATION" for i in self.issues) else "needs_verification" if self.issues else "passed" if changed else "no_change"
        return {"status": status, "issues": self.issues, "impacts": list(dict.fromkeys(self.impacts))}


def validate(spec):
    preflight = Preflight(spec)
    try:
        return preflight.run()
    except (TypeError, InvalidOperation):
        preflight.issue("INPUT", "input", "Malformed field types in preflight evidence; use the documented scalar and collection shapes.")
        return preflight.result(False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON with operation, current, changes and resolved context")
    args = parser.parse_args()
    try:
        result = validate(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        result = {"status": "blocked", "issues": [{"code": "INPUT", "field": "input", "message": "Cannot read a valid preflight JSON object."}], "impacts": []}
    print(json.dumps(result, indent=2))
    return 0 if result["status"] in {"passed", "no_change"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
