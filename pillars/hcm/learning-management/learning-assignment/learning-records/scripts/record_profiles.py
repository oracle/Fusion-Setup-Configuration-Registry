"""Hand an eligible initiative to the existing Learning Assignment Profiles workflow."""

from record_dates import day
from record_evidence import require_export_chain
from record_stages import NeedsInput, need, next_steps
import profile_audience
import profile_preparation


def review_profile(plan, stage_id, observations, profile_inputs, people, *, intersection=None):
    require_export_chain(plan, [stage_id], observations)
    result = next_steps(plan, observations)[stage_id]
    if (
        plan["steps"][stage_id]["action"] != "ensure-profile"
        or result["status"] != "Needs approved execution"
    ):
        raise NeedsInput("Reconcile the existing initiative and all required history first.")
    spec = result["values"]
    args = dict(profile_inputs)
    context = need(args, "context")
    if plan["target"] not in (context.get("origin"), context.get("environment")) or (
        not plan["scope"].get("principal") or plan["scope"]["principal"] != context.get("principal")
    ):
        raise NeedsInput("Bind the profile review to the Learning Records target and principal.")
    if day(plan["scope"]["businessDate"]) != args.get("product_date"):
        raise NeedsInput("Use the same target business date for the initiative.")
    if spec["item"] != need(args, "catalog_item").get("learningItemNumber"):
        raise NeedsInput("Resolve the same catalog item for the profile and its records.")
    user = dict(args.get("user", {}))
    fields = dict(
        assignmentProfileTitle=spec["name"],
        learningItemNumber=spec["item"],
        enableRenewals="Y" if spec["renewals"] else "N",
    )
    if not spec["renewals"]:
        fields.update(
            assignmentType=spec["AssignmentType"], assignmentSubType=spec["AssignmentSubType"]
        )
    if spec["renewals"]:
        fields["assignmentType"] = "ORA_REQUIRE_ASSIGNMENT"
        args["renewal_model"] = spec["policy"]
        validity = dict(args.get("validity_model") or {})
        required = dict(
            validity={"mode": "Derived from renewals"},
            prior={"rule": "Reassign regardless"},
            expire_current="Calculate from renewal values",
        )
        if any(k in validity and validity[k] != v for k, v in required.items()):
            raise NeedsInput("Reconcile the profile's existing renewal and prior-completion policy.")
        args["validity_model"] = {**validity, **required}
        ids = {}
        for person in people:
            number = need(person, "number")
            if number in ids:
                raise NeedsInput("Resolve a unique person number for each expected audience member.")
            ids[number] = person.get("id")
        expected = [ids.get(n) for n in spec["expectedAudience"]]
        if not expected or any(p is None for p in expected) or len(set(expected)) != len(expected):
            raise NeedsInput("Resolve the eligible roster to unique secured person IDs.")
        pop = need(args, "population")
        issues = profile_audience.validate_evaluation(
            pop,
            args["audience_sources"],
            context=context,
            now=args["now"],
            max_age_seconds=args["max_age_seconds"],
        )
        if issues or set(map(str, expected)) != set(pop["evidence"]["person_ids"]):
            raise NeedsInput("The secured profile audience differs from the approved intersection.")
        if spec["criteria"]:
            if len(args["criteria"]) != 1 or not spec.get("audienceReference"):
                raise NeedsInput(
                    "Resolve one dynamic audience that implements all requested conditions."
                )
            selected = profile_audience.definition(args["audience_sources"])[0]
            if selected["type"] not in {
                "ORA_WORKER_ASGN_FLTRD_LST",
                "ORA_LEARNER_ASGN_FLTRD_LST",
                "ORA_DEST_ANALYSIS",
                "ORA_LEARNING_ORGANIZATION",
            } or selected["identity"] != str(spec["audienceReference"]):
                raise NeedsInput("Select the qualified named audience and verify its rule definition.")
            if (
                not intersection
                or intersection.get("context") != context
                or intersection.get("definition") != selected
                or not intersection.get("definitionRevision")
                or intersection.get("conditions") != spec["criteria"]
                or sorted(intersection.get("roster", [])) != spec["roster"]
            ):
                raise NeedsInput(
                    "Verify the saved audience definition applies the roster and each requested condition together."
                )
        args["audience_policy"] = "fdd_strict"
    for key, value in {**spec.get("profileSettings", {}), **fields}.items():
        if key in user and user[key] != value:
            raise NeedsInput("Reconcile the conflicting profile setting " + key + ".")
        user[key] = value
    if any(k in fields and fields[k] != v for k, v in spec.get("profileSettings", {}).items()):
        raise NeedsInput("Reconcile the requested profile settings with its renewal purpose.")
    args["user"] = user
    return profile_preparation.review_for_proposal(**args)
