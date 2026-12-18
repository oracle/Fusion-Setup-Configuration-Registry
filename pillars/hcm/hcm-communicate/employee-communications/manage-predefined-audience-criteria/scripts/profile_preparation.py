"""Communicate profile conversion; shared by the live session and offline recipe tests."""
from dataclasses import asdict, replace

SUPPORTING_TABS = {
    'postal_code_range': 'Postal Code Ranges', 'service_area': 'Service Areas',
    'age': 'Derived Factors - Age', 'compensation_level': 'Derived Factors - Comp',
    'length_of_service': 'Derived Factors - LOS',
    'combined_age_los': 'Derived Factors - Age and LOS',
    'hours_worked': 'Derived Factors - Hours Worked',
    'full_time_equivalent': 'Derived Factors - FTE',
}
CRITERION_GROUPS = {
    'postal_code_range': ('Postal Code Range', 'Postal Code Ranges'),
    'service_area': ('Service Area', 'Service Areas'), 'age': ('Age',),
    'compensation_level': ('Compensation',), 'length_of_service': ('Length of Service',),
    'combined_age_los': ('Age and Service', 'Combined Age and Length of Service'),
    'hours_worked': ('Hours Worked',), 'full_time_equivalent': ('Full-Time Equivalent',),
}

def plan_exclusions(xml, profiles, supporting, tabs, reason):
    """Reduce captured data with dependency closure, without changing sources.

    This is a scope plan, not validation bypass or authorization to import.
    A fresh live session must validate and obtain approval of the reduced data.
    """
    selected = set(tabs)
    if not selected or selected - set(SUPPORTING_TABS.values()) or not reason.strip():
        raise ValueError('Affected-tab exclusions require known tabs and a nonblank reason.')
    keys = {key for key, tab in SUPPORTING_TABS.items() if tab in selected}
    if 'postal_code_range' in keys:
        keys.add('service_area')
    if keys & {'age', 'length_of_service'}:
        keys.add('combined_age_los')
    kinds = {xml._normalized(label) for key in keys for label in CRITERION_GROUPS[key]}
    removed_criteria, reduced_profiles, empty_profiles = [], [], []
    for profile in profiles:
        retained = []
        for criterion in profile.criteria:
            if xml._normalized(criterion.kind) in kinds:
                removed_criteria.append({'profile': profile.name, **asdict(criterion)})
            else:
                retained.append(criterion)
        if not retained:
            empty_profiles.append(profile.name)
        reduced_profiles.append(replace(profile, criteria=retained))
    removed_objects = []
    for key, tab in SUPPORTING_TABS.items():
        if key in keys:
            for item in supporting[key]:
                identity = getattr(item, 'name', None)
                if identity is None:
                    identity = f'{item.from_value}-{item.to_value}'
                removed_objects.append({'tab': tab, 'name': identity})
    reduced_supporting = {key: [] if key in keys else list(items)
                          for key, items in supporting.items()}
    report = {'reason': reason, 'requestedTabs': [tab for tab in SUPPORTING_TABS.values() if tab in selected],
              'excludedTabs': [tab for key, tab in SUPPORTING_TABS.items() if key in keys],
              'removedObjects': removed_objects, 'removedCriteria': removed_criteria,
              'emptyProfiles': empty_profiles,
              'remainingCriterionCounts': {p.name: len(p.criteria) for p in reduced_profiles},
              'remainingObjectCounts': {key: len(items) for key, items in reduced_supporting.items()},
              'populationImpact': 'Removing criteria can broaden the qualifying audience; eligibility outcomes require testing.'}
    return reduced_profiles, reduced_supporting, report

DUPLICATE = "The eligibility profile name you entered is already in use. The name must be unique within the enterprise"

def validate_rows(xml, rows):
    header, cols = xml._find_header(rows)
    seen = set()
    current = None
    required = {"profile_type": {"participant", "prtp"},
                "profile_usage": {"employee communications", "ora emp communication"},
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
            (profile.profile_usage, {"ora emp communication", "employee communications"}, "Employee Communications"),
        ):
            if xml._normalized(value) not in allowed:
                raise ValueError(f"{label} required")
    # The parent supports ANE at its profile boundary. Reuse its full criterion
    # converter on temporary copies, then apply the validated Communicate-only APS value.
    # Never mutate the captured profiles or the parent's global value mappings.
    converted = xml.convert_profiles(
        template, [replace(p, assignment_to_use="Any assignment - enterprise") for p in profiles],
        lookup_resolver=resolver, package_reference_names=package_reference_names)
    for row in converted:
        if xml._local_name(row.tag) == "EligibilityProfileVORow":
            xml._set_element(row, "AsmtToUseCd", "APS")
    return converted
