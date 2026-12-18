#!/usr/bin/env python3
"""Offline Periods preflight. Reads verified evidence; never calls or writes Fusion."""

import argparse
import copy
from datetime import date
import importlib.util
import json
from pathlib import Path
import re


# Reuse the task's issue, evidence, permission and collection contracts.
_spec = importlib.util.spec_from_file_location("period_shared", Path(__file__).with_name("validate_sections_content.py"))
_shared = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_shared)
flag = _shared.flag
CHILD_IDS = {"periods": "TmplPeriodId", "dueDates": "TmplPeriodDateId",
             "questionnaires": "TmplPeriodQstnrId", "documentTypes": "TmplPeriodDocumentTypeId",
             "eligibilityProfiles": "TalentEligibilityProfileObjectId",
             "sections": "SectionId", "roleActions": "TmplRoleActionId", "roles": "TmplRoleId"}


def day(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}([/-])\d{2}\1\d{2}", value):
        raise ValueError("Expected YYYY-MM-DD or YYYY/MM/DD")
    return date.fromisoformat(value.replace("/", "-"))


def comparable(field, value):
    if field in {"NominalFromDate", "NominalToDate", "DueDate", "DateFrom", "DateTo"}:
        if value in (None, ""):
            return None
        try:
            return day(value)
        except ValueError:
            pass
    return _shared.comparable(field, value)


def period_value_issues(values):
    """Check fields present in a final FSM row; stateful checks live below."""
    issues = []
    for field, limit in (("CustomaryName", 240), ("ShortName", 10)):
        if field in values and (not isinstance(values[field], str) or not values[field].strip() or len(values[field]) > limit):
            issues.append((field, f"is required and must contain at most {limit} characters"))
    dates = {}
    for field in ("NominalFromDate", "NominalToDate", "DueDate"):
        if field not in values or (field == "DueDate" and values[field] in (None, "")):
            continue
        try:
            dates[field] = day(values[field])
        except ValueError:
            issues.append((field, "must be a valid date in YYYY-MM-DD or YYYY/MM/DD format"))
    if "NominalFromDate" in dates and "NominalToDate" in dates and dates["NominalToDate"] < dates["NominalFromDate"]:
        issues.append(("NominalToDate", "must be on or after the period start"))
    if "DueDate" in dates and "NominalFromDate" in dates and dates["DueDate"] < dates["NominalFromDate"]:
        issues.append(("DueDate", "must be on or after the period start"))
    if values.get("TemplateTypeCode") == "ORA_ANYTIME" and values.get("DueDate") not in (None, ""):
        issues.append(("DueDate", "cannot be populated for an Anytime template; preserve blank task rows"))
    return issues


class Preflight(_shared.Preflight):
    def __init__(self, spec):
        super().__init__(spec)
        self.supplied = {}

    def merge(self, owner, patch_owner, child, path, existing=True):
        """Complete membership with identity-plus-patch rows; no implicit deletes."""
        before = self.collection(owner, child, path) if existing else []
        patches = self.collection(patch_owner, child, path)
        if before is None or patches is None:
            return []
        identity = CHILD_IDS[child]
        old, seen, result = {}, set(), []
        for row in before:
            key = row.get(identity)
            if key in (None, "") or str(key) in old:
                self.issue("NEEDS_VERIFICATION", path, "Read unique generated identities for every current child.")
                return []
            old[str(key)] = row
        for index, patch in enumerate(patches):
            loc = f"{path}[{index}]"
            self.supplied[loc] = set(patch)
            key = str(patch[identity]) if patch.get(identity) not in (None, "") else f"new:{index}"
            if key in seen:
                self.issue("DUPLICATE", loc, "A child identity occurs more than once.")
            seen.add(key)
            previous = old.get(key)
            if patch.get(identity) not in (None, "") and previous is None:
                self.issue("NEEDS_VERIFICATION", loc, "Existing identity is absent from this parent; new rows must omit generated IDs.")
                continue
            row, changed = copy.deepcopy(previous or {}), set()
            for field, value in patch.items():
                if field in CHILD_IDS:
                    nested = self.merge(previous or {}, patch, field, loc + "." + field, previous is not None)
                    row[field] = [r[2] for r in nested]
                    if previous is None or any(r[3] for r in nested) or len(row[field]) != len(self.collection(previous, field, loc + "." + field) or []):
                        changed.add(field)
                else:
                    row[field] = copy.deepcopy(value)
                    if previous is None or field not in previous or comparable(field, value) != comparable(field, previous[field]):
                        changed.add(field)
                        if previous is not None and field not in previous:
                            self.issue("NEEDS_VERIFICATION", loc + "." + field, "Read the current value before evaluating this change.")
                        if field.endswith("Flag") and flag(value) is None:
                            self.issue("INPUT", loc + "." + field, "Expected a boolean or Y/N.")
            result.append((loc, previous, row, changed))
        if old.keys() - seen:
            self.issue("UNSUPPORTED", path, "Removing rows requires a supported deletion workflow; FSM omission is not deletion.")
            if child == "periods":
                for key in old.keys() - seen:
                    self.document_lock(old[key], path, "Delete this period")
            elif child in {"questionnaires", "dueDates"}:
                self.document_lock(owner, path, "Remove period questionnaires or task rows")
        return result

    def document_lock(self, period, path, action):
        value = flag(period.get("DocumentExistsFlag"))
        if value is None:
            self.issue("NEEDS_VERIFICATION", path, "Read DocumentExistsFlag for this period; template-level state is not a substitute.")
        elif value:
            self.issue("NOT_ALLOWED", path, action + " is not allowed because performance documents already exist for this period.")

    def effective_collection(self, child):
        if child in self.changes:
            return [r[2] for r in self.merge(self.current, self.changes, child, child, self.update)]
        return self.collection(self.current, child, child)

    def sections(self):
        sections = self.effective_collection("sections")
        if any(s.get("SectionTypeCode") in (None, "") for s in sections or []):
            self.issue("NEEDS_VERIFICATION", "sections", "Read all effective section types before evaluating period dependencies.")
            return None
        return sections

    def flow(self):
        flow = self.context.get("process_flow")
        if not isinstance(flow, dict) or self.effective.get("ProcessFlowId") in (None, "") or str(flow.get("ProcessFlowId")) != str(self.effective["ProcessFlowId"]):
            self.issue("NEEDS_VERIFICATION", "context.process_flow", "Resolve the selected process flow and its complete taskNames collection.")
            return {}
        return flow

    def flow_sections(self, sections):
        flow = self.flow()
        if not flow:
            return

        def enabled(*names):
            return any(flag(flow.get(name)) is True for name in names)

        types = {_shared.section_type(s["SectionTypeCode"]) for s in sections}
        goal_types = {"REG", "ORA_DYNAMIC_SKILLS", "GOAL", "ORA_DEVGOAL"}
        feedback = {kind for kind, active in (
            ("MFF", enabled("MgrFinalFeedbackFlag")),
            ("WFF", enabled("WkrFinalFeedbackFlag", "WkrFinalFeedbckFlag"))) if active}
        if not feedback and enabled("FinalFeedbackFlag"):
            feedback = {"MFF", "WFF"}
        evaluates = enabled("WkrSelfEvalFlag", "MgrEvalsWkrFlag", "MgrEvalOfWrkrFlag")
        if evaluates or feedback:
            if types & {"MFF", "WFF"} != feedback:
                required = ", ".join(sorted(feedback)) or "neither MFF nor WFF"
                present = ", ".join(sorted(types & {"MFF", "WFF"})) or "none"
                self.issue("NOT_ALLOWED", "sections", "The process flow requires " + required +
                           " final-feedback sections (MFF: Manager; WFF: Worker); present: " + present +
                           ". Correct the sections or select a compatible flow before adding a period.")
            if evaluates and not types - {"MFF", "WFF"}:
                self.issue("NOT_ALLOWED", "sections", "Worker or manager evaluation requires at least one section other than final feedback before adding a period.")
            if enabled("AssignPcpnsFlag", "AssignParticipantsFlag") and not types & (goal_types | {"QUESTIONNAIRE", "OS"}):
                self.issue("NOT_ALLOWED", "sections", "Participant feedback requires a competency, dynamic skills, goal, questionnaire or overall summary section before adding a period.")
        if enabled("ConfirmCriteriaFlag") and not types & goal_types:
            self.issue("NOT_ALLOWED", "sections", "Set Goals requires a competency, dynamic skills, performance goal or development goal section before adding a period.")

    def date_field(self, owner, field, path):
        try:
            return day(owner.get(field))
        except ValueError:
            self.issue("NEEDS_VERIFICATION", path + "." + field, "Read a valid date for this dependency.")
            return None

    def dates(self, row, path):
        review = self.evidence("review_periods", "ReviewPeriodId", row.get("ReviewPeriodId"), path)
        bounds = [self.date_field(owner, field, loc) for owner, field, loc in (
            (self.effective, "DateFrom", "template"), (self.effective, "DateTo", "template"),
            (review, "StartDate", "review_period"), (review, "EndDate", "review_period"))]
        try:
            start, end = day(row.get("NominalFromDate")), day(row.get("NominalToDate"))
        except ValueError:
            return
        lower, upper, review_start, review_end = bounds
        if (lower and start < lower) or (upper and end > upper) or (review_start and start < review_start):
            self.issue("NOT_ALLOWED", path, "Period dates must be within the template range and start on or after the review-period start.")
        if review_end and end > review_end:
            self.issue("NEEDS_VERIFICATION", path + ".NominalToDate", "Existing FSCR guidance requires review-period containment, but the supplied UI does not enforce the review end. Verify target support before proceeding; do not import to discover this restriction.")

    def name(self, row, old, path):
        name = row.get("CustomaryName")
        if not isinstance(name, str) or not name.strip():
            return
        matches = self.collection(self.context.get("period_name_matches", {}), name, "context.period_name_matches")
        for match in matches or []:
            if match.get("CustomaryName") != name or match.get("TmplPeriodId") in (None, "") or match.get("TemplateDefnId") in (None, ""):
                self.issue("NEEDS_VERIFICATION", path, "Name lookup must contain exact names with verified period and template identities.")
            elif old is None or str(match["TmplPeriodId"]) != str(old["TmplPeriodId"]) or str(match["TemplateDefnId"]) != str(self.current.get("TemplateDefnId")):
                self.issue("DUPLICATE", path + ".CustomaryName", "This customary name already belongs to another period; resolve a unique name before archive preparation.")

    def questionnaires(self, rows, old, path):
        sections = self.sections()
        qsections = [s for s in sections or [] if s.get("SectionTypeCode") == "QUESTIONNAIRE"]
        if not rows:
            return
        if sections is not None and len(qsections) != 1:
            self.issue("NOT_ALLOWED", path, "Questionnaires require exactly one Questionnaire section.")
            return
        if not qsections:
            return
        section = qsections[0]
        roles = self.effective_collection("roles")
        actions = self.collection(section, "roleActions", "sections.roleActions")
        if roles is None or actions is None:
            return
        if any(r.get("RoleTypeCode") in (None, "") for r in roles):
            self.issue("NEEDS_VERIFICATION", path, "Read template role types before verifying Questionnaire Worker access.")
            return
        workers = [r for r in roles if r.get("RoleTypeCode") == "WORKER"]
        if not any(any(r.get(k) not in (None, "") and str(r[k]) == str(a.get(k)) for k in ("TmplRoleId", "RoleId")) for r in workers for a in actions):
            self.issue("NOT_ALLOWED", path, "The Questionnaire section must retain Worker access.")
        previous = {str(v.get("TmplPeriodQstnrId")): v for v in self.collection(old, "questionnaires", path) or []} if old else {}
        seen = set()
        for row in rows:
            role_key = "TmplRoleId" if row.get("TmplRoleId") not in (None, "") else "RoleId"
            role = [r for r in roles or [] if row.get(role_key) not in (None, "") and str(r.get(role_key)) == str(row[role_key])]
            if len(role) != 1 or not any(row.get(role_key) not in (None, "") and str(a.get(role_key)) == str(row[role_key]) for a in actions or []):
                self.issue("NOT_ALLOWED", path, "The questionnaire owner must be a template role with access to the Questionnaire section.")
            if len(role) == 1 and row.get("RoleId") not in (None, "") and str(row["RoleId"]) != str(role[0].get("RoleId")):
                self.issue("INPUT", path, "RoleId differs from the selected template role.")
            key = str(role[0].get("RoleId", role[0].get("TmplRoleId"))) if len(role) == 1 else str(row.get(role_key))
            if key in seen:
                self.issue("DUPLICATE", path, "Only one questionnaire assignment is allowed per role per period.")
            seen.add(key)
            section_key = "SectionId" if section.get("SectionId") not in (None, "") else "SectionDefId"
            if row.get(section_key) in (None, "") or str(row[section_key]) != str(section.get(section_key)):
                self.issue("NEEDS_VERIFICATION", path, "Bind the questionnaire to the selected Questionnaire section in the validated FSM graph.")
            before = previous.get(str(row.get("TmplPeriodQstnrId")))
            if before is not None and all(comparable(f, row.get(f)) == comparable(f, before.get(f)) for f in ("QuestionnaireId", "TmplRoleId", "RoleId", "SectionId")):
                continue
            if row.get("QuestionnaireId") in (None, ""):
                self.issue("INPUT", path, "QuestionnaireId is required.")
            q = self.evidence("questionnaires", "QuestionnaireId", row.get("QuestionnaireId"), path)
            for field, expected in (("SubscriberId", "1"), ("Status", "A"), ("LatestVersion", "Y"), ("TemplateFlag", False)):
                if field not in q:
                    self.issue("NEEDS_VERIFICATION", path, "Read questionnaire " + field + " through the declared lookup.")
                elif (flag(q[field]) != expected if isinstance(expected, bool) else str(q[field]) != expected):
                    self.issue("NOT_ALLOWED", path, "Select an active latest non-template Performance questionnaire.")
            if flag(section.get("IncludeQstnrScoringFlag")) is None:
                self.issue("NEEDS_VERIFICATION", path, "Read Questionnaire section scoring configuration.")
            elif flag(section["IncludeQstnrScoringFlag"]):
                self.require(q.get("ScoredFlag"), path, "A scored Questionnaire section requires a scored questionnaire.")

    def children(self, row, old, changed, path, dates_changed):
        for child in ("questionnaires", "documentTypes", "eligibilityProfiles", "dueDates"):
            if child not in changed and not (child == "eligibilityProfiles" and "ShortName" in changed) and not (child == "dueDates" and dates_changed):
                continue
            rows = self.collection(row, child, path + "." + child)
            if rows is None:
                continue
            for value in rows:
                for owner_field in ("TmplPeriodId", "TalentObjectId"):
                    if value.get(owner_field) not in (None, "") and (row.get("TmplPeriodId") in (None, "") or str(value[owner_field]) != str(row["TmplPeriodId"])):
                        self.issue("INPUT", path + "." + child, "Child ownership differs from the selected period; do not copy generated IDs into new rows.")
            if child == "questionnaires":
                if old is not None:
                    self.document_lock(old, path + ".questionnaires", "Change questionnaire assignments")
                self.questionnaires(rows, old, path + ".questionnaires")
            else:
                identity = {"documentTypes": "DocumentTypeId", "eligibilityProfiles": "EligibilityProfileId", "dueDates": "StepCode"}[child]
                seen = set()
                for value in rows:
                    key = value.get(identity)
                    if key in (None, ""):
                        self.issue("INPUT", path + "." + child, identity + " is required.")
                    elif str(key) in seen:
                        self.issue("DUPLICATE", path + "." + child, "Duplicate " + identity + " within this period.")
                    seen.add(str(key))
            if child == "eligibilityProfiles":
                old_profiles = {str(v.get("TalentEligibilityProfileObjectId")): v for v in self.collection(old, child, path + "." + child) or []} if old else {}
                for value in rows:
                    before = old_profiles.get(str(value.get("TalentEligibilityProfileObjectId")))
                    if before is None:
                        value.setdefault("RequiredFlag", False)
                        value.setdefault("TalentObjectType", "TEMPLATE_PERIOD")
                        value.setdefault("ColumnValue", row.get("ShortName"))
                    elif "ShortName" in changed and value.get("ColumnValue") == before.get("ColumnValue"):
                        value["ColumnValue"] = row.get("ShortName")
                    if "RequiredFlag" not in value:
                        self.issue("NEEDS_VERIFICATION", path + ".eligibilityProfiles", "Resolve the profile RequiredFlag; default false only for a newly added association.")
                    elif flag(value["RequiredFlag"]) is None:
                        self.issue("INPUT", path + ".eligibilityProfiles", "RequiredFlag must be a boolean or Y/N.")
                    if value.get("TalentObjectType") != "TEMPLATE_PERIOD":
                        self.issue("INPUT", path + ".eligibilityProfiles", "TalentObjectType must be TEMPLATE_PERIOD.")
                    if value.get("ColumnValue") != row.get("ShortName") or row.get("ShortName") in (None, ""):
                        self.issue("INPUT", path + ".eligibilityProfiles", "ColumnValue must equal the final owning period ShortName; update all affected associations together.")
            if child == "dueDates":
                tasks = self.collection(self.flow(), "taskNames", "context.process_flow.taskNames")
                task_codes = [t.get("TaskCode") for t in tasks or []]
                if tasks is not None and (None in task_codes or "" in task_codes or len(set(task_codes)) != len(task_codes)):
                    self.issue("NEEDS_VERIFICATION", path, "Read a complete process-flow task list with unique TaskCodes.")
                supplied = {v.get("StepCode") for v in rows}
                if tasks is not None and (supplied - set(task_codes) or (old is None and supplied != set(task_codes))):
                    self.issue("NOT_ALLOWED", path + ".dueDates", "New periods need one row per selected flow task; task codes must belong to that flow.")
                for value in rows:
                    if value.get("DueDate") not in (None, "") and self.effective.get("TemplateTypeCode") in (None, ""):
                        self.issue("NEEDS_VERIFICATION", path, "Read template type before setting a task due date.")
                    if value.get("DueDate") not in (None, "") and row.get("NominalFromDate") in (None, ""):
                        self.issue("NEEDS_VERIFICATION", path, "Read period start before setting a task due date.")
                    for field, message in period_value_issues({"DueDate": value.get("DueDate"), "NominalFromDate": row.get("NominalFromDate"), "TemplateTypeCode": self.effective.get("TemplateTypeCode")}):
                        self.issue("INPUT", path + ".dueDates." + field, message)

    def run(self):
        if not isinstance(self.spec, dict) or self.spec.get("operation") not in ("create", "update"):
            self.issue("INPUT", "operation", "Use create or update; deletion requires a supported workflow.")
            return self.result(False)
        self.current, self.changes, self.context = (self.spec.get("current", {}), self.spec.get("changes"), self.spec.get("context", {}))
        if not all(isinstance(v, dict) for v in (self.current, self.changes, self.context)) or not isinstance(self.context.get("period_name_matches", {}), dict):
            self.issue("INPUT", "input", "current, changes, context and period_name_matches must be objects.")
            return self.result(False)
        if not isinstance(self.context.get("profiles", {}), dict):
            self.issue("INPUT", "context.profiles", "Must be an object.")
            return self.result(False)
        self.update = self.spec["operation"] == "update"
        self.effective = {**self.current, **self.changes}
        if not self.update and self.current:
            self.issue("INPUT", "current", "Create must not carry an existing snapshot.")
        root_dates = any(f in self.changes and comparable(f, self.changes[f]) != comparable(f, self.current.get(f)) for f in ("DateFrom", "DateTo", "TemplateTypeCode"))
        if "periods" not in self.changes and not (self.update and root_dates):
            return self.result(False)
        if self.update and not self.current.get("TemplateDefnId"):
            self.issue("NEEDS_VERIFICATION", "TemplateDefnId", "Read the exact current template.")
        periods = self.merge(self.current, self.changes if "periods" in self.changes else self.current, "periods", "periods", self.update)
        any_change = root_dates or any(r[3] for r in periods)
        if any_change:
            permission, access = self.context.get("can_manage"), self.context.get("authenticated_access")
            if flag(access) is False:
                self.require(False, "permission", "Authenticated access to the selected target was denied.")
            elif permission is not None:
                self.require(permission, "permission", "The workflow must verify permission to manage Performance Templates.")
            else:
                self.require(access, "permission", "Verify authenticated access through a fresh declared read in the selected target and session.")
                if flag(access) is True:
                    self.impacts.append("Manage permission is unverified; Fusion enforces write authorization on the approved FSM/Data Loader operation. Do not retry a denied write.")
            names = [r[2].get("CustomaryName") for r in periods if isinstance(r[2].get("CustomaryName"), str)]
            if len(set(names)) != len(names):
                self.issue("DUPLICATE", "periods.CustomaryName", "Customary names must be unique across the final period collection.")
        new_sections = self.sections() if any(old is None for _, old, _, _ in periods) else None
        if new_sections and self.effective.get("ProcessFlowId") not in (None, ""):
            self.flow_sections(new_sections)
        for path, old, row, changed in periods:
            if not changed and not root_dates:
                continue
            if row.get("TemplateDefnId") not in (None, "") and str(row["TemplateDefnId"]) != str(self.effective.get("TemplateDefnId")):
                self.issue("INPUT", path, "Period belongs to a different template.")
            if old is not None and "ReviewPeriodId" in changed:
                self.document_lock(old, path + ".ReviewPeriodId", "Change the review period")
            dates_changed = old is None or root_dates or bool(changed & {"ReviewPeriodId", "NominalFromDate", "NominalToDate"})
            if old is None or "ReviewPeriodId" in changed:
                review = self.evidence("review_periods", "ReviewPeriodId", row.get("ReviewPeriodId"), path)
                for field, source in (("NominalFromDate", "StartDate"), ("NominalToDate", "EndDate")):
                    if field not in self.supplied[path] and source in review:
                        row[field] = review[source]
                self.impacts.append("On an accepted review-period selection, default omitted period dates from the selected review period and revalidate all due dates.")
            if old is None:
                if self.effective.get("ProcessFlowId") in (None, ""):
                    self.issue("NOT_ALLOWED", path, "Select a process flow before adding a period.")
                sections = new_sections
                if sections == []:
                    self.issue("NOT_ALLOWED", path, "Add at least one section before adding a period.")
                goals = [s for s in sections or [] if _shared.section_type(s.get("SectionTypeCode")) == "GOAL"]
                if goals:
                    use_goals = flag(goals[0].get("UseWorkerGoalsFlag"))
                    if use_goals is None:
                        self.issue("NEEDS_VERIFICATION", path, "Read effective Goals-section UseWorkerGoalsFlag before defaulting the period algorithm.")
                    else:
                        algorithm = "ORA_GOALPLAN" if use_goals else "ORA_NONE"
                        if "GoalAlgorithmTypeCode" in row and row["GoalAlgorithmTypeCode"] != algorithm:
                            self.issue("NOT_ALLOWED", path + ".GoalAlgorithmTypeCode", "New-period algorithm must agree with effective Goals-section UseWorkerGoalsFlag.")
                        self.impacts.append("Default new-period GoalAlgorithmTypeCode from effective Goals-section UseWorkerGoalsFlag: " + algorithm + ". Preserve existing section synchronization invariants.")
                self.impacts.append("Default AvailableToUseFlag to true only for a new period without an explicit value.")
                if "eligibilityProfiles" not in row:
                    inherited = self.effective_collection("eligibilityProfiles")
                    row["eligibilityProfiles"] = []
                    for value in inherited or []:
                        if value.get("EligibilityProfileId") in (None, "") or flag(value.get("RequiredFlag")) is None:
                            self.issue("NEEDS_VERIFICATION", path, "Read template eligibility identity and RequiredFlag before inheriting profiles.")
                            continue
                        row["eligibilityProfiles"].append({"EligibilityProfileId": value["EligibilityProfileId"], "RequiredFlag": value["RequiredFlag"], "TalentObjectType": "TEMPLATE_PERIOD", "ColumnValue": row.get("ShortName")})
                    changed.add("eligibilityProfiles")
                    self.impacts.append("Initialize omitted new-period eligibility from effective template profiles and Required flags; bind new period ownership without copying generated IDs.")
                if "dueDates" not in row:
                    tasks = self.collection(self.flow(), "taskNames", "context.process_flow.taskNames")
                    row["dueDates"] = [{"StepCode": t.get("TaskCode"), "DueDate": None} for t in tasks or []]
                    self.impacts.append("Create one blank due-date row per selected flow task for the new period, including Anytime templates.")
                for field in ("CustomaryName", "ShortName", "ReviewPeriodId", "NominalFromDate", "NominalToDate"):
                    if row.get(field) in (None, ""):
                        self.issue("INPUT", path + "." + field, "Required for a new period.")
            if old is None or "CustomaryName" in changed:
                self.name(row, old, path)
                if old is not None:
                    self.impacts.append("Rebuild changed period and descendant business keys from the final customary name using the fresh export schema; preserve source identity.")
            if "ReviewPeriodId" in changed and row.get("ReviewPeriodId") in (None, ""):
                self.issue("INPUT", path + ".ReviewPeriodId", "Review period is required and cannot be cleared.")
            fields = set(changed) | ({"NominalFromDate", "NominalToDate"} if dates_changed else set())
            for field, message in period_value_issues({f: row.get(f) for f in fields if f in {"CustomaryName", "ShortName", "NominalFromDate", "NominalToDate"}}):
                self.issue("INPUT", path + "." + field, message)
            if dates_changed:
                self.dates(row, path)
            if "ShortName" in changed:
                self.impacts.append("Set all owning eligibility ColumnValue fields to the final ShortName in the same FSM graph.")
            if "LockMgrShareForCalibFlag" in changed:
                flow = self.flow()
                profile = self.context.get("profiles", {}).get("ORA_HRA_COMP_CALIBRATION_STATUS_ENABLED")
                if flag(flow.get("AllowShareLockForCalibFlag")) is None or flag(profile) is None:
                    self.issue("NEEDS_VERIFICATION", path, "Verify process-flow share-lock capability and effective calibration-status profile; missing is not N.")
                elif not flag(flow["AllowShareLockForCalibFlag"]) or flag(profile):
                    self.issue("NEEDS_VERIFICATION", path, "Calibration lock is hidden for this configuration. Verify supported FSM behavior before changing it; preserve existing hidden values.")
            self.children(row, old, changed, path, dates_changed)
        return self.result(any_change)


def validate(spec):
    preflight = Preflight(spec)
    try:
        return preflight.run()
    except (TypeError, AttributeError, ValueError):
        preflight.issue("INPUT", "input", "Malformed field types; use the documented scalar and collection shapes.")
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
