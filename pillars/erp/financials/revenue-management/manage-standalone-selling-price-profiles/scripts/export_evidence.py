"""Check observed FSM export identity against the governed export job."""
import re


def require_completed_export(process_type, process_status):
    if process_type != "EXPORT" or process_status != "COMPLETED":
        raise ValueError(f"Expected a completed export (EXPORT/COMPLETED); got {process_type!r}/{process_status!r}.")


def verify_export(previous, observed, expected_request):
    for field in ("ProcessEnv", "ProcessRelease"):
        if not previous.get(field) or previous[field] != observed.get(field):
            raise ValueError(f"Export {field} differs from the baseline.")
    require_completed_export(observed.get("ProcessType"), observed.get("ProcessStatus"))
    reference = previous.get("ESSRequestId", "")
    actual = observed.get("ESSRequestId", "")
    if not all(re.fullmatch(r"[1-9][0-9]*", v or "") for v in (reference, actual, expected_request)):
        raise ValueError("Expected positive ESS export request IDs.")
    if actual != expected_request or int(actual) <= int(reference):
        raise ValueError("Expected a fresh export from the specified ESS request.")
