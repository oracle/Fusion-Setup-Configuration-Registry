"""Task-local batch identity and partition rules; no I/O or execution services."""

from create_option_contract import ROLES

PARENT = "PJO_FINANCIAL_PLAN_TYPE.csv"
LINK = "PJO_FINANCIAL_PLAN_TYPE.Name"

# A shared CSV header represents these otherwise omitted create values as blanks.
# Other heterogeneous masks stay held rather than guessing null/default behavior.
BLANK_UNION = {
    PARENT: {"Description", "EndDate"},
    # Budget nulls and Forecast non-A N are materialized before aggregation.
    # An omitted all-task Forecast summary flag is natively nullable.
    "PJO_PLAN_OPTION_GEN_OPT.csv": {"GenActAmtsThruCode", "MapActSummaryFlag"},
}


def blank_union_provenance(member, field, row):
    """Permit only nullable new-record cells with an established meaning.

    Each record has already passed standalone validation. An absent conversion
    triplet means no setup conversion was requested for that role; a non-fixed
    conversion has no fixed date. Neither case may borrow a neighbor's choice.
    Partial triplets and every other mixed mask remain held.
    """
    if field in BLANK_UNION.get(member, set()):
        return "nullable create value omitted by this record; shared CSV column"
    if member != "PJO_PLAN_OPTION_GEN_OPT.csv":
        return None
    for role in ROLES:
        triplet = {role + suffix for suffix in ("RateType", "RateDateType", "RateDate")}
        if field not in triplet:
            continue
        if not any(row.get(key) for key in triplet):
            return "unrequested conversion role; all conversion values remain native null"
        if (field == role + "RateDate" and row.get(role + "RateType")
                and row.get(role + "RateDateType") in {
                    "START_DATE_BUDGET", "END_DATE_BUDGET",
                    "START_DATE_FORECAST", "END_DATE_FORECAST",
                }):
            return "non-fixed conversion date type; fixed date is inapplicable and remains native null"
        return None
    return None


def names(model, require):
    values = [row["Name"] for row in model["tables"][PARENT]]
    require(bool(values), "PARENT_REQUIRED")
    require(
        len({name.strip().casefold() for name in values}) == len(values),
        "BATCH_NAME_COLLISION",
    )
    return values


def partition(model, name):
    """Partition an already globally parsed capture; never synthesize a capture."""
    return {
        **model,
        "tables": {
            member: [
                row for row in rows
                if row["Name" if member == PARENT else LINK] == name
            ]
            for member, rows in model["tables"].items()
        },
    }


def intents(intent, parent_names, require):
    require(
        isinstance(intent, dict)
        and set(intent) == {"records"}
        and isinstance(intent["records"], dict)
        and set(intent["records"]) == set(parent_names)
        and all(isinstance(value, dict) for value in intent["records"].values()),
        "BATCH_INTENT_PARENT_COVERAGE",
    )
    return intent["records"]
