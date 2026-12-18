"""Calendar-aware planning for course renewals. Actual generation is verified separately."""

from __future__ import annotations

from calendar import monthrange
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import profile_renewal
from record_stages import NeedsInput, need


def day(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value).replace("/", "-"))
    except ValueError:
        raise NeedsInput("Supply a valid calendar date (YYYY-MM-DD or YYYY/MM/DD).") from None


def hdl_date(value):
    text = str(value)
    if "T" in text or " " in text:
        try:
            stamp = datetime.fromisoformat(text.replace("/", "-").replace("Z", "+00:00"))
        except ValueError:
            raise NeedsInput("Supply a valid timestamp with its time zone.") from None
        if stamp.utcoffset() is None:
            raise NeedsInput("Specify the source time zone for this timestamp.")
        return stamp.astimezone(timezone.utc).strftime("%Y/%m/%d %H:%M:%S")
    return day(value).strftime("%Y/%m/%d")


def shift(value, duration, direction=1):
    number = int(duration["number"]) * direction
    if duration["unit"] == "Days":
        return value + timedelta(days=number)
    months = number * (12 if duration["unit"] == "Years" else 1)
    year, month = divmod(value.year * 12 + value.month - 1 + months, 12)
    return date(year, month + 1, min(value.day, monthrange(year, month + 1)[1]))


def validate_policy(policy):
    result = profile_renewal.validate_renewal(policy)
    if result["issues"]:
        raise NeedsInput(
            "Resolve renewal policy fields: " + ", ".join(e["field"] for e in result["issues"])
        )


def expiry_recommendation(histories, policy):
    """Offer one possible expiry basis supported by real dated pairs, pending confirmation."""
    if (
        not isinstance(policy, dict)
        or policy.get("rule") not in {None, profile_renewal.RELATIVE}
        or policy.get("due")
    ):
        return None
    pairs = set()
    for row in histories:
        if (
            row.get("CycleState") == "PastCompleted"
            and row.get("ExpiryDate")
            and row.get("CompletionDate")
        ):
            try:
                completed, expiry = (
                    day(hdl_date(row[k]).split()[0]) for k in ("CompletionDate", "ExpiryDate")
                )
            except NeedsInput:
                return None
            if completed >= expiry:
                return None
            pairs.add((completed, expiry))
    if len(pairs) < 2:
        return None
    first, end = max(pairs)
    choices = (
        ("Years", end.year - first.year),
        ("Months", (end.year - first.year) * 12 + end.month - first.month),
        ("Days", (end - first).days),
    )
    for unit, number in choices:
        duration = {"number": number, "unit": unit}
        if 0 < number <= profile_renewal.LIMITS[unit] and all(
            shift(start, duration) == expiry for start, expiry in pairs
        ):
            return {
                "rule": profile_renewal.RELATIVE,
                "due": {**duration, "when": "After most recent completion date"},
                "basis": f"{len(pairs)} distinct supplied completion and expiry pairs have this interval.",
                "illustration": {"completion": first.isoformat(), "expiry": end.isoformat()},
                "nextAction": "Confirm this expiry basis and supply any unresolved renewal opening rule.",
            }
    return None


def next_schedule(policy, completion, prior_due=None, *, calendar_anchor=None):
    validate_policy(policy)
    latest = day(completion)
    rule = policy["rule"]
    if rule == profile_renewal.RELATIVE:
        due = shift(latest, policy["due"])
    else:
        calendar = policy["calendar"]
        cadence = policy["cadence"]
        month = int(calendar.get("month", latest.month))
        dom = int(calendar["day"])
        anchor = date(latest.year, month, min(dom, monthrange(latest.year, month)[1]))
        if int(cadence["number"]) > 1:
            if not calendar_anchor:
                raise NeedsInput("Resolve the calendar cycle anchor for this multi-period renewal.")
            origin = day(calendar_anchor)
            if origin.day != min(dom, monthrange(origin.year, origin.month)[1]) or (
                cadence["unit"] == "Years" and origin.month != month
            ):
                raise NeedsInput("The cycle anchor does not match the approved calendar rule.")
            step_months = int(cadence["number"]) * (12 if cadence["unit"] == "Years" else 1)
            elapsed = (latest.year - origin.year) * 12 + latest.month - origin.month
            offset = max(elapsed // step_months, 0) * step_months
            anchor = shift(origin, {"number": offset, "unit": "Months"})
            anchor = anchor.replace(day=min(dom, monthrange(anchor.year, anchor.month)[1]))
        if anchor <= latest:
            anchor = shift(anchor, cadence)
            anchor = anchor.replace(day=min(dom, monthrange(anchor.year, anchor.month)[1]))
        if rule == profile_renewal.FIXED_START:
            return anchor, shift(anchor, policy["due"])
        due = anchor
    start = policy["start"]
    if start["when"] == "Before due date":
        opened = shift(due, start, -1)
    elif start["when"] == "After most recent completion date":
        opened = shift(latest, start)
    else:
        if not prior_due:
            raise NeedsInput("Supply the prior completion due date used by the renewal rule.")
        opened = shift(day(prior_due), start)
    if opened >= due:
        raise NeedsInput("The renewal opening must precede its deadline.")
    return opened, due


def expand_pattern(pattern):
    """Expand only explicitly confirmed facts inside each learner's eligible interval."""
    if pattern.get("confirmed") is not True:
        raise NeedsInput("Confirm the actual historical completion pattern and population.")
    anchor, end = day(need(pattern, "first")), day(need(pattern, "through"))
    if end < anchor:
        raise NeedsInput("Historical coverage ends before its first cycle.")
    span = need(pattern, "interval")
    if (
        not isinstance(span, dict)
        or span.get("unit") not in {"Days", "Months", "Years"}
        or type(span.get("number")) is not int
        or span["number"] <= 0
    ):
        raise NeedsInput("Supply a positive calendar interval for the historical pattern.")
    learners = need(pattern, "learners")
    histories = []
    cycle = anchor
    index = 0
    while cycle <= end:
        for learner in learners:
            number = need(learner, "LearnerNumber")
            if day(need(learner, "eligibleFrom")) <= cycle <= day(learner.get("eligibleThrough", end)):
                histories.append(
                    dict(
                        pattern.get("defaults", {}),
                        LearnerNumber=number,
                        CycleState="PastCompleted",
                        CompletionDate=cycle.isoformat(),
                        provenance="Confirmed historical pattern",
                    )
                )
        if cycle == end:
            break
        index += 1
        cycle = shift(anchor, dict(span, number=index * span["number"]))
    return histories
