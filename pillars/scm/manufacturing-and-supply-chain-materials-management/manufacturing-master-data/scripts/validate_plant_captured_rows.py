"""Compare this SCM task's captured rows with its ERP-derived mutation plan.

This local check performs no file, schema, credential, archive or Fusion access.
The assisted caller supplies reviewed minimal rows from the retained ERP plan;
this function does not resolve identities or establish ERP planning readiness.
"""
from collections import Counter
from typing import Any


TASK_CODE = "ORA_RCS_MANAGE_MFG_PLANT_DATA_ACCESS_FOR_USERS"
TASK_NAME = "Manage Manufacturing Plant Data Access for Users"


def validate_captured_rows(
    event: dict[str, Any],
    expected_rows: list[dict[str, str]],
    *,
    business_object: str,
    sequence: int,
) -> None:
    """Raise ValueError unless captured data exactly matches reviewed ERP rows.

    Accept the real Data Loader event before serialization, without demanding
    an archive/digest or reading the original source again. Native sources and
    SET commands require their own review and cannot be silently ignored here.
    """
    def require(condition: bool, message: str) -> None:
        if not condition:
            raise ValueError(message)

    require(isinstance(event, dict), "A current Data Loader event is required.")
    plan = event.get("taskValidation")
    require(isinstance(plan, dict), "Task validation scope is missing.")
    require(
        event.get("state") == "awaiting_task_rules"
        and plan.get("taskCode") == TASK_CODE
        and plan.get("taskName") == TASK_NAME
        and plan.get("taskValidationStatus") == "ready"
        and plan.get("executionRoute") == "data-loader"
        and type(sequence) is int and sequence > 0
        and type(plan.get("sequence")) is int
        and plan["sequence"] == sequence,
        "The current SCM task scope or validation phase does not match.",
    )
    require(isinstance(business_object, str) and bool(business_object.strip()),
            "The verified loader discriminator is required.")
    require(event.get("nativeSources") == [],
            "Native sources need separate ERP evidence review; do not ignore them.")
    require(isinstance(expected_rows, list) and bool(expected_rows),
            "Reviewed executable ERP rows are required; exclude proven no-ops.")
    for row in expected_rows:
        require(isinstance(row, dict) and bool(row), "ERP row shape is invalid.")
        require(all(isinstance(k, str) and bool(k) and isinstance(v, str)
                    for k, v in row.items()), "ERP row fields must preserve text values.")
    records = event.get("records")
    require(isinstance(records, list) and bool(records), "Captured records are missing.")
    actual_rows = []
    for record in records:
        require(isinstance(record, dict) and record.get("setCommands") in ([], ()),
                "Unexpected source controls require review.")
        sections = record.get("sections")
        require(isinstance(sections, list) and bool(sections), "Captured sections are missing.")
        for section in sections:
            require(isinstance(section, dict), "Captured section shape is invalid.")
            require(section.get("discriminator") == business_object,
                    "An unrelated captured section is not part of the ERP plan.")
            headers, rows = section.get("headers"), section.get("rows")
            require(isinstance(headers, (list, tuple)) and bool(headers)
                    and all(isinstance(k, str) and bool(k) for k in headers)
                    and len(set(headers)) == len(headers), "Captured headers are invalid.")
            require(isinstance(rows, (list, tuple)), "Captured rows are missing.")
            directives = section.get("directives")
            if directives is not None:
                require(isinstance(directives, (list, tuple))
                        and len(directives) == len(rows)
                        and all(x == "MERGE" for x in directives),
                        "An unplanned data directive is not permitted.")
            for values in rows:
                require(isinstance(values, (list, tuple)) and len(values) == len(headers)
                        and all(isinstance(v, str) for v in values),
                        "Captured values do not preserve the reviewed row shape.")
                actual_rows.append(dict(zip(headers, values)))
    identity = lambda row: tuple(sorted(row.items()))
    require(Counter(map(identity, actual_rows)) == Counter(map(identity, expected_rows)),
            "Captured assignments differ from the reviewed ERP plan.")
