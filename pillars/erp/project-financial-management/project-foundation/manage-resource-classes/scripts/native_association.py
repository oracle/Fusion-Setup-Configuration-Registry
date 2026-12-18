"""Offline preserving seeded-class association; no network or master creation."""
from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import re
import sys

import native_fsm as native

SCHEMA = json.loads(Path(__file__).with_name("native-association-schema.json").read_text())
ORG = "ORA_PROJECT_UNIT_ORGANIZATION.csv"
INFO = "PRJ_PROJECT_UNIT_ORGANIZATION.csv"
CLASS = "ORA_PROJECT_UNIT_ORGANIZATION_CLASSIFICATION.csv"
UNIT = "PJF_PROJECT_UNIT.csv"
ASSIGN = "PJF_PROJECT_UNIT_REFERENCE_DATA_SET_ASSIGNMENT.csv"
TYPE = "PJF_PROJECT_EXPENDITURE_TYPE.csv"
LINKAGE = "PJF_EXPENDITURE_TYPE_LINKAGE.csv"
SET = "PJF_PROJECT_EXPENDITURE_TYPE_ST.csv"
TYPE_LINK = "PJF_PROJECT_EXPENDITURE_TYPE.ExpenditureTypeName"
CLASS_LINKAGES = {"Labor": {"OT", "ST"}, "Equipment": {"USG", "WIP"},
                  "Material Items": {"INV", "WIP"},
                  "Financial Resources": {"BTC", "ER", "VI", "USG", "PJ"}}


def require(condition, message):
    native.require(condition, message)


def calendar(value):
    require(isinstance(value, str) and re.fullmatch(r"\d{4}[-/]\d{2}[-/]\d{2}", value),
            "Association reference date must use ISO or native calendar form")
    return date.fromisoformat(value.replace("/", "-"))


def in_interval(row, asof):
    start = calendar(row["EffectiveStartDate"])
    end = calendar(row["EffectiveEndDate"])
    require(start <= end, "Association organization reference interval is reversed")
    require(start <= asof <= end, "Selected project unit reference is outside its effective interval")


def reference_tables(references, environment, release):
    require(isinstance(references, dict) and set(references) == set(SCHEMA),
            "Association requires all four qualified owning reference exports")
    tables = {}
    for label, specification in SCHEMA.items():
        members = references[label]
        require(set(members) == set(specification["headers"]) | {native.META},
                "Association reference native member set changed")
        metadata = members[native.META]
        if label == "assignments":
            # This owning task exports PU determinants, not BU/other assignment
            # families. Accept only its exact fixed determinantType=PU scope;
            # no unit, name, set or group filter may narrow the reference data.
            xml = native.ET.fromstring(metadata)
            scopes = [element for element in xml.iter()
                      if element.tag.rsplit("}", 1)[-1] == "MigrationProcessScopeValueCSVMetadata"]
            populated = [scope for scope in scopes if list(scope)]
            if populated:
                require(len(populated) == 1 and len(list(populated[0])) == 1,
                        "Project-unit assignment reference has unsupported scope")
                scope_row = list(populated[0])[0]
                scope_keys = [child.tag.rsplit("}", 1)[-1] for child in scope_row]
                require(scope_row.tag.rsplit("}", 1)[-1] == "MigrationProcessScopeValueCSVMetadataVORow"
                        and len(scope_keys) == len(set(scope_keys)), "Assignment scope has duplicate or unknown native fields")
                values = {child.tag.rsplit("}", 1)[-1]: child.text or "" for child in scope_row}
                expected = {"BusinessObjectShortName": ASSIGN[:-4], "ScopeValueBoAttributeId": "determinantType",
                            "ScopeValueBoAttributeValue": "PU", "ScopeValueBoAttributeValueCode": "PU"}
                require(all(values.get(key) == value for key, value in expected.items())
                        and not set(values) - set(expected) - {"ProcessId", "MigScopeValueSetId"},
                        "Only the owning assignment task fixed PU determinant scope is supported")
                populated[0].clear()
                # Check the remaining metadata with the existing generic parser;
                # original protected reference bytes are neither changed nor emitted.
                metadata = native.ET.tostring(xml)
        current_release, descriptors = native.metadata(metadata, specification["task_code"], environment)
        require(current_release == release, "Association reference release differs from Resource Classes")
        require([list(d) for d in descriptors] == specification["descriptors"],
                "Association native reference XML schema changed")
        tables[label] = {name: native.table(members[name], header)[1]
                         for name, header in specification["headers"].items()}
    return tables


def exactly_one(rows):
    require(len(rows) == 1, "Association reference must identify exactly one matching row")
    return rows[0]


def request_values(request):
    require(isinstance(request, dict) and set(request) in (
        {"resource_class", "project_unit_code", "expenditure_type"},
        {"resource_class", "project_unit_code", "project_unit_name", "expenditure_type"}),
        "Additive association requires only class, explicit unit code/name and expenditure type")
    require(request["resource_class"] in native.CLASSES, "Select one existing seeded resource class")
    require(all(isinstance(value, str) and value.strip() for value in request.values()),
            "Association business values must be explicit nonblank text")
    return request


def resolve(references, *, environment, release, request, evaluation_date, current_children=None,
            hours_meaning=None, seeded_parent_omitted=False):
    request_values(request)
    tables = reference_tables(references, environment, release)
    organizations = tables["organizations"]
    info = exactly_one([row for row in organizations[INFO]
                        if row["OrgInformationContext"] == "PRJ_PU_ATTRIBUTES"
                        and row["OrgInformation1"] == request["project_unit_code"]])
    code = info["OrganizationCode"]
    organization = exactly_one([row for row in organizations[ORG] if row["OrganizationCode"] == code])
    classification = exactly_one([row for row in organizations[CLASS]
                                  if row["OrganizationCode"] == code
                                  and row["ClassificationCode"] == "PRJ_PROJECT_UNIT"])
    require(organization["ClassificationCode"] == "PRJ_PROJECT_UNIT"
            and classification["Status"] == "A", "Selected unit must have active project-unit classification")
    identity = info["OrganizationId"]
    require(re.fullmatch(r"[1-9][0-9]{0,17}", identity)
            and classification["OrganizationId"] == identity,
            "Organization information and classification identities conflict")
    name = organization["Name"]
    require(name.strip() and ("project_unit_name" not in request or request["project_unit_name"] == name),
            "Selected project-unit name conflicts with resolved organization")
    require(len([row for row in organizations[ORG] if row["Name"] == name]) == 1,
            "Project-unit portable native name is ambiguous")
    # Clock ownership is explicit; no SysEffectiveDate/ProcessDate/workstation substitution.
    occurrences = [row for row in (current_children or {}).values() if row["Name"] == name]
    if evaluation_date is not None:
        asof = calendar(evaluation_date)
        for row in (organization, info, classification):
            in_interval(row, asof)
        current_organization = "checked_against_supplied_date"
    elif not occurrences and seeded_parent_omitted:
        # Without an exported group, Fusion resolves the project unit on its own clock.
        starts = [calendar(row["EffectiveStartDate"]) for row in (organization, info, classification)]
        ends = [calendar(row["EffectiveEndDate"]) for row in (organization, info, classification)]
        require(max(starts) <= min(ends), "Project-unit reference intervals do not overlap")
        current_organization = "deferred_to_fusion"
    else:
        require(occurrences and all(row["ClassificationCode"] == "PRJ_PROJECT_UNIT"
                                    and row["EffectiveStartDate"] == organization["EffectiveStartDate"]
                                    for row in occurrences),
                "No-date association requires identical current native organization occurrence")
        # The current child VO filters organization TRUNC(SYSDATE). Require the
        # information/classification intervals to cover that whole organization
        # interval rather than guessing where the database clock falls within it.
        org_start = calendar(organization["EffectiveStartDate"])
        org_end = calendar(organization["EffectiveEndDate"])
        require(org_start <= org_end, "Association organization reference interval is reversed")
        for row in (info, classification):
            require(calendar(row["EffectiveStartDate"]) <= org_start
                    and calendar(row["EffectiveEndDate"]) >= org_end,
                    "No-date association information/classification must cover native organization interval")
        current_organization = "current_organization_from_native_baseline"
    implemented = exactly_one([row for row in tables["implemented_units"][UNIT] if row["Name"] == name])
    require(implemented["Name"] == name, "Project-unit implementation membership is missing")
    assignment = exactly_one([row for row in tables["assignments"][ASSIGN]
                              if row["Name"] == name and row["ReferenceGroupName"] == "PJF_TRANSACTION_TYPES"])
    set_code = assignment["SetCode"]
    require(set_code.strip(), "Project transaction-type assignment has no verified SetCode")
    expenditure_name = request["expenditure_type"]
    types = tables["expenditure_types"]
    expenditure = exactly_one([row for row in types[TYPE] if row["ExpenditureTypeName"] == expenditure_name])
    linkages = [row for row in types[LINKAGE] if row[TYPE_LINK] == expenditure_name]
    linkage_codes = [row["SystemLinkageFunction"] for row in linkages]
    require(len(linkage_codes) == len(set(linkage_codes))
            and bool(set(linkage_codes) & CLASS_LINKAGES[request["resource_class"]]),
            "Selected expenditure type requires a distinct eligible class linkage")
    if request["resource_class"] == "Equipment":
        # The export contains the translated UOM meaning, not the canonical
        # code. The owning lookup must resolve HOURS in the selected language.
        require(isinstance(hours_meaning, str) and hours_meaning.strip()
                and expenditure["UnitOfMeasure1"] == hours_meaning,
                "Equipment expenditure type requires independently resolved HOURS meaning")
    exactly_one([row for row in types[SET] if row[TYPE_LINK] == expenditure_name and row["SetCode"] == set_code])
    # Resource Classes does not impose an additional expenditure active-date filter.
    class_id = native.CLASSES[request["resource_class"]]
    child = {native.LINK: class_id, "ResourceClassId": class_id, "ClassificationCode": "PRJ_PROJECT_UNIT",
             "Name": name, "ExpenditureTypeName": expenditure_name,
             "EffectiveStartDate": organization["EffectiveStartDate"]}
    return child, {"projectUnitCode": request["project_unit_code"], "organizationId": identity,
                   "transactionSetCode": set_code, "organizationEvaluationDate": evaluation_date,
                   "currentOrganizationQualification": current_organization,
                   "nativeChildDateSource": "organization.EffectiveStartDate",
                   "implementedMembership": "matched_owning_export"}


def plan(baseline, template, references, *, environment, request, evaluation_date=None, hours_meaning=None,
         spread=None):
    request_values(request)
    current = native.current_baseline(baseline, template, environment)
    class_id = native.CLASSES[request["resource_class"]]
    parent = current["parents"].get(class_id)
    seeded_parent_omitted = parent is None
    if seeded_parent_omitted:
        require(spread is not None, "A seeded parent omitted by export requires the target Spread Curves export")
        parent = native.seeded_parent(class_id, native.resolve_seeded_curve(spread, environment, current["release"]))
    child, evidence = resolve(references, environment=environment, release=current["release"],
                              request=request, evaluation_date=evaluation_date,
                              current_children=current["children"], hours_meaning=hours_meaning,
                              seeded_parent_omitted=seeded_parent_omitted)
    key = (class_id, child["Name"])
    require(key not in current["children"], "Class/project-unit pair already exists; replacement is outside additive scope")
    children = [dict(row) for (parent, _), row in current["children"].items() if parent == class_id]
    proposal = {native.META: baseline[native.META],
                native.PARENT: native.csv_bytes(native.PARENT, [parent]),
                native.CHILD: native.csv_bytes(native.CHILD, children + [child])}
    return proposal, {"status": "locally_prepared_pending_native_validation", "taskCode": native.TASK,
                      "operation": "add_expenditure_default", "resourceClass": request["resource_class"], "addedChild": child,
                      "baselineSource": "seeded_default" if seeded_parent_omitted else "export",
                      "preservedChildRows": len(children), "referenceEvidence": evidence,
                      "serverValidation": "not_run", "importStatus": "not_submitted", "errors": []}


def compare_readback(readback, baseline, expected_proposal, *, environment):
    before = native.resource_package(baseline, environment)
    after = native.resource_package(readback, environment)
    proposal = native.resource_package(expected_proposal, environment)
    require(expected_proposal[native.META] == baseline[native.META], "Association readback expectation changed native metadata")
    require(len(proposal["parents"]) == 1, "Association requires exactly one selected parent")
    class_id = next(iter(proposal["parents"]))
    proposed_parent = proposal["parents"][class_id]
    prior_parent = before["parents"].get(class_id)
    require(proposed_parent == (prior_parent or native.seeded_parent(class_id, proposed_parent["Name"])),
            "Association readback expectation changed selected parent")
    prior = {key: row for key, row in before["children"].items() if key[0] == class_id}
    require(all(proposal["children"].get(key) == row for key, row in prior.items())
            and all(key[0] == class_id for key in proposal["children"])
            and len(proposal["children"]) == len(prior) + 1,
            "Association expectation must preserve existing children and add exactly one")
    expected_children = dict(before["children"])
    expected_children.update(proposal["children"])
    require(before["release"] == after["release"] and before["schema"] == after["schema"]
            and after["parents"] == (before["parents"] | proposal["parents"])
            and after["children"] == expected_children,
            "Association readback differs from one additive child and full preserved baseline")
    return {"status": "locally_matches_readback", "taskCode": native.TASK, "errors": [],
            "completion": "requires qualified independent readback and terminal native import evidence"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["prepare", "validate", "readback"])
    for name in ("baseline", "environment", "request", "template", *SCHEMA):
        parser.add_argument("--" + name.replace("_", "-"), required=True)
    parser.add_argument("--evaluation-date")
    parser.add_argument("--hours-meaning", help="Authoritative HOURS lookup meaning in the selected target language; required for Equipment")
    parser.add_argument("--spread", help="Current Spread Curves export when the selected seeded parent was omitted")
    parser.add_argument("--proposal")
    parser.add_argument("--output")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        baseline = native.unpack(Path(args.baseline).read_bytes())
        references = {label: native.unpack(Path(getattr(args, label)).read_bytes()) for label in SCHEMA}
        spread = native.unpack(Path(args.spread).read_bytes()) if args.spread else None
        expected, result = plan(baseline, native.unpack(Path(args.template).read_bytes()), references,
                                environment=args.environment, request=json.loads(Path(args.request).read_text()),
                                evaluation_date=args.evaluation_date, hours_meaning=args.hours_meaning, spread=spread)
        if args.command in {"validate", "readback"}:
            require(args.proposal, "Association validation/readback requires a native --proposal ZIP")
            actual = native.unpack(Path(args.proposal).read_bytes())
            if args.command == "readback":
                result = compare_readback(actual, baseline, expected, environment=args.environment)
            else:
                native.check_proposal(actual, expected, args.environment)
        elif not args.dry_run:
            require(args.output, "Association preparation requires --output or --dry-run")
            destination = Path(args.output).absolute()
            project = Path(__file__).resolve().parents[6] / "project"
            require(destination.is_relative_to(project) and len(destination.relative_to(project).parts) >= 3
                    and destination.relative_to(project).parts[0] != "_template"
                    and destination.relative_to(project).parts[1] == "exports",
                    "Association ZIP belongs in selected project exports")
            data = native.archive(expected)
            with native.original_output(destination) as stream:
                stream.write(data)
            result.update(artifact=str(destination), sha256=native.sha(data))
        print(json.dumps(result, indent=2))
        return 0
    except (OSError, ValueError, TypeError, KeyError, native.ET.ParseError, native.csv.Error) as error:
        reason = str(error) if isinstance(error, native.ContractError) else "Association input failed; review qualified artifacts"
        print(json.dumps({"status": "blocked", "taskCode": native.TASK, "errors": [reason],
                          "serverValidation": "not_run", "importStatus": "not_submitted"}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
