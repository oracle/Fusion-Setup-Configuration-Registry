#!/usr/bin/env python3
"""Offline Events create-contract checks; never authorizes a Fusion write."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


PARENT_SCHEDULE_FIELDS = frozenset({
    "eventTimezone", "eventStartDateUTC", "eventEndDateUTC",
    "eventStartDate", "eventEndDate",
})
ACTIVITY_IDENTIFIERS = frozenset({"activityId", "activityNumber"})
EVENT_NUMBER = re.compile(r"[A-Za-z0-9]+\Z")


ISO_SECONDS = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:Z|[+-]\d{2}:\d{2})\Z")


def validate_create_contract(value: object) -> dict:
    """Check Events business fields and schedules; core owns loader validation.

    The caller derives the graph from core-verified artifact facts. This helper
    does not perform loader validation, complete task validation or grant approval.
    """
    issues: list[dict] = []
    schedules: list[dict] = []

    def reject(code: str, path: str, message: str) -> None:
        issues.append({"code": code, "path": path, "message": message})

    if not isinstance(value, dict) or not isinstance(value.get("event"), dict):
        reject("INVALID_INPUT", "event", "Supply one proposed event object.")
        return {"status": "BLOCKED", "issues": issues, "activitySchedules": schedules}
    event = value["event"]
    if 'learningItemType' in event and event['learningItemType'] not in ('ORA_IN_PERSON', 'ORA_WEBINAR'):
        reject('INVALID_EVENT_SUBTYPE', 'event.learningItemType', 'Resolve In-person or Webinar from the selected delivery mode; the generic catalog category is not an Event subtype.')
    for name in ("learningItemTitle", "learningItemVisibility"):
        if not isinstance(event.get(name), str) or not event[name].strip():
            reject("MISSING_IDENTITY", f"event.{name}", "Supply explicit event identity and visibility.")
    number = event.get("learningItemNumber")
    if "learningItemNumber" in event and (not isinstance(number, str) or not EVENT_NUMBER.fullmatch(number)):
        reject("INVALID_EVENT_NUMBER", "event.learningItemNumber",
               "Use ASCII letters and digits only (A-Z, a-z, 0-9); spaces, underscores and other special characters are not allowed. Preserve supplied values for correction rather than silently rewriting them.")
    for name in sorted(PARENT_SCHEDULE_FIELDS.intersection(event)):
        reject("PARENT_SCHEDULE_INPUT", f"event.{name}",
               "Omit this parent field; preserve the requested schedule on activities. Describe writability does not override business rules.")
    def enabled(name):
        return event.get(name) in (True, 'Y', 'true')
    for name in ('eventCapacityEnabled', 'eventWaitlistEnabled', 'eventWaitlistMaximumEnabled'):
        if name in event and event[name] not in ('Y', 'N'):
            reject('INVALID_FLAG', 'event.' + name, 'Use the explicit enabled or disabled wire value Y or N; correct or explicitly remove invalid optional values.')
    if enabled('eventCapacityEnabled'):
        try:
            maximum = int(event['eventCapacityMaximum'])
            minimum = int(event.get('eventCapacityMinimum', '0'))
            if maximum < 1 or minimum < 0 or minimum > maximum:
                raise ValueError()
        except (ValueError, TypeError, KeyError):
            reject('INVALID_CAPACITY', 'event.eventCapacityMaximum',
                   'Enabled capacity needs a positive maximum and a nonnegative minimum no greater than maximum.')
    if enabled('eventWaitlistMaximumEnabled') and (
            not enabled('eventWaitlistEnabled') or event.get('eventWaitlistMaximum') is None):
        reject('INVALID_WAITLIST', 'event.eventWaitlistMaximumEnabled',
               'An enabled waitlist limit requires waitlisting and an explicit nonnegative maximum.')
    if event.get('eventWaitlistMaximum') is not None:
        try:
            limit = int(event['eventWaitlistMaximum'])
            if limit < 0 or limit > 0 and not (
                    enabled('eventWaitlistEnabled') and enabled('eventWaitlistMaximumEnabled')):
                raise ValueError()
        except (ValueError, TypeError):
            reject('INVALID_WAITLIST', 'event.eventWaitlistMaximum',
                   'A positive waitlist maximum requires both waitlisting and its limit to be enabled; zero is an inactive limit.')
    activities = event.get("activities")
    if not isinstance(activities, list) or not activities:
        reject("ACTIVITY_REQUIRED", "event.activities", "Event creation, including Draft, requires at least one scheduled activity in the same create operation.")
        activities = []
    for index, activity in enumerate(activities):
        path = f"event.activities[{index}]"
        if not isinstance(activity, dict):
            reject("INVALID_ACTIVITY", path, "Each activity must be an object.")
            continue
        for name in sorted(ACTIVITY_IDENTIFIERS.intersection(activity)):
            reject("ACTIVITY_IDENTIFIER_INPUT", f"{path}.{name}", "Omit create identifiers; retain server-returned identifiers for later operations.")
        zone_name = activity.get("timezone")
        try:
            if not isinstance(zone_name, str) or not zone_name.strip():
                raise ValueError("missing timezone")
            zone = ZoneInfo(zone_name)
        except (ValueError, ZoneInfoNotFoundError):
            reject("INVALID_TIMEZONE", f"{path}.timezone", "Supply an IANA timezone available in the local timezone database (install tzdata if needed).")
            zone = None
        parsed: dict[str, datetime] = {}
        for name in ("startDate", "endDate"):
            text = activity.get(name)
            try:
                if not isinstance(text, str) or not ISO_SECONDS.fullmatch(text):
                    raise ValueError("ISO offset datetime required")
                date = datetime.fromisoformat(text.replace("Z", "+00:00"))
            except ValueError:
                reject("INVALID_SCHEDULE", f"{path}.{name}", "Supply YYYY-MM-DDTHH:MM:SS with an explicit offset, without fractional seconds.")
                continue
            if date.second != 0:
                reject("SECONDS_TRUNCATED", f"{path}.{name}", "The server truncates seconds; agree a minute-aligned schedule before approval.")
                continue
            if zone is None:
                continue
            # Mirror the server's local-time + ZoneId conversion, rather than
            # trusting an offset that the server itself ignores.
            local = date.replace(tzinfo=None)
            zoned = local.replace(tzinfo=zone)
            roundtrip = zoned.astimezone(timezone.utc).astimezone(zone)
            if roundtrip.replace(tzinfo=None) != local:
                reject("NONEXISTENT_LOCAL_TIME", f"{path}.{name}", "This local time does not exist across the daylight-saving transition.")
                continue
            if local.replace(tzinfo=zone, fold=1).utcoffset() != zoned.utcoffset():
                reject("AMBIGUOUS_LOCAL_TIME", f"{path}.{name}", "This local time occurs twice; resolve the ambiguity against the server's zone conversion before approval.")
                continue
            if date.utcoffset() != zoned.utcoffset():
                reject("OFFSET_ZONE_MISMATCH", f"{path}.{name}", "The explicit offset must match the named timezone on the activity date.")
                continue
            parsed[name] = zoned.astimezone(timezone.utc)
        if len(parsed) == 2:
            if parsed["startDate"] >= parsed["endDate"]:
                reject("INVALID_INTERVAL", path, "The activity must end after it starts.")
            else:
                schedules.append({"activityIndex": index,
                                  "startUTC": parsed["startDate"].isoformat().replace("+00:00", "Z"),
                                  "endUTC": parsed["endDate"].isoformat().replace("+00:00", "Z")})
    ordered = sorted(schedules, key=lambda item: item["startUTC"])
    for previous, current in zip(ordered, ordered[1:]):
        if current["startUTC"] < previous["endUTC"]:
            reject("OVERLAPPING_ACTIVITIES", "event.activities", "Activities may be adjacent but must not overlap.")
    return {"status": "BLOCKED" if issues else "ELIGIBLE_FOR_FURTHER_VALIDATION",
            "issues": issues, "activitySchedules": schedules}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path, help="Proposed event business graph JSON.")
    parser.add_argument("--generate-number", action="store_true", help="Deprecated: Fusion generates numbers on create; returns a capability blocker.")
    args = parser.parse_args()
    if args.generate_number:
        if args.input is not None:
            parser.error("--generate-number cannot be combined with an input file")
        print(json.dumps({"status": "BLOCKED", "issues": [{"code": "FUSION_NUMBER_GENERATION_REQUIRED", "message": "Fusion assigns OLC plus WLF_LEARNING_ITEM_NUMBER_SQ on create. Verify loader correlation without a supplied number, or choose Create Custom Learning Item Number."}]}))
        return 1
    if args.input is None:
        parser.error("supply an input file or --generate-number")
    try:
        result = validate_create_contract(json.loads(args.input.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError) as error:
        result = {"status": "BLOCKED", "issues": [{"code": "INVALID_INPUT", "message": str(error)}], "activitySchedules": []}
    print(json.dumps(result, indent=2))
    return 1 if result["status"] == "BLOCKED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
