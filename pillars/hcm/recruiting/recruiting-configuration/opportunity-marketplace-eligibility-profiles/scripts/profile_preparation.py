"""OM profile conversion; shared by the live session and offline recipe tests."""
from dataclasses import replace

DUPLICATE = "The eligibility profile name you entered is already in use. The name must be unique within the enterprise"

def validate_rows(xml, rows):
    header, cols = xml._find_header(rows)
    seen = set()
    current = None
    required = {"profile_type": {"participant", "prtp"},
                "profile_usage": {"opportunity marketplace", "ora opp market place"},
                "assignment_to_use": {"specific assignment", "aps"}}
    for number, row in enumerate(rows[header + 1:], header + 2):
        if not any(str(v).strip() for v in row):
            continue
        name = xml._cell(row, cols["profile_name"]).strip()
        if name:
            if name.casefold() in seen:
                raise ValueError(DUPLICATE)
            seen.add(name.casefold())
            current = name
        if current is None:
            raise ValueError(f"Row {number}: criterion before profile")
        for field, allowed in required.items():
            value = xml._cell(row, cols[field])
            if (name or value.strip()) and xml._normalized(value) not in allowed:
                raise ValueError(f"Row {number}: invalid {field}: {value!r}")
    profiles = xml.parse_profiles(rows)
    if not profiles:
        raise ValueError("Participant Eligibility must contain a profile")
    for profile in profiles:
        xml._mapped_profile_value("status", profile.status)
    return profiles

def render_profiles(xml, template, profiles, resolver, package_reference_names=None):
    for profile in profiles:
        for value, allowed, label in (
            (profile.assignment_to_use, {"aps", "specific assignment"}, "Specific assignment"),
            (profile.profile_type, {"prtp", "participant"}, "Participant"),
            (profile.profile_usage, {"ora opp market place", "opportunity marketplace"}, "Opportunity Marketplace"),
        ):
            if xml._normalized(value) not in allowed:
                raise ValueError(f"{label} required")
    # The parent supports ANE at its profile boundary. Reuse its full criterion
    # converter on temporary copies, then apply the validated OM-only APS value.
    # Never mutate the captured profiles or the parent's global value mappings.
    converted = xml.convert_profiles(
        template, [replace(p, assignment_to_use="Any assignment - enterprise") for p in profiles],
        lookup_resolver=resolver, package_reference_names=package_reference_names)
    for row in converted:
        if xml._local_name(row.tag) == "EligibilityProfileVORow":
            xml._set_element(row, "AsmtToUseCd", "APS")
    return converted
