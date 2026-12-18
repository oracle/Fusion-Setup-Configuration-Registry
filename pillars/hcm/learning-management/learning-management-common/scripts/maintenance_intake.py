"""Parse business change requests; never produce loader rows or authorize writes."""
from __future__ import annotations

LEGACY_GROUP_HEADERS = ("Action", "Group Identifier Type", "Group Identifier", "Role",
                 "Person Identifier Type", "Person", "Criterion ID")
GROUP_HEADERS = (*LEGACY_GROUP_HEADERS, "Selection Method", "Details")
PARTICIPANT_METHODS = {"Person", "Person number list", "Person work email list",
                       "Worker assignments filtered list", "Learning assignments filtered list", "Analysis report criteria"}
PATH_HEADERS = ("Action", "Path Identifier Type", "Path Identifier",
                "Section Reference Type", "Section Reference", "Section Title",
                "Activity Type", "Activity Reference Type", "Activity Reference")
PERSON_TYPES = {"Person ID", "Name", "Person Number", "Work Email", "Username"}


def _decimal(value, label):
    if not value.isascii() or not value.isdecimal() or len(value) > 18:
        raise ValueError(f"{label}: supply an exact decimal ID as text (at most 18 digits).")


def parse_changes(rows, kind):
    headers = GROUP_HEADERS if kind == "user-groups" else PATH_HEADERS if kind == "learning-paths" else None
    if headers is None:
        raise ValueError("Unknown maintenance task.")
    if kind == "user-groups" and rows and tuple(rows[0]) == LEGACY_GROUP_HEADERS:
        headers = LEGACY_GROUP_HEADERS
    if not rows or tuple(rows[0]) != headers:
        raise ValueError("Changes: keep the template headers in their original order.")
    requests, seen = [], set()
    for line, cells in enumerate(rows[1:], 2):
        if not any(str(v).strip() for v in cells):
            continue
        if len(cells) > len(headers) and any(str(v).strip() for v in cells[len(headers):]):
            raise ValueError(f"Changes row {line}: unexpected populated columns.")
        values = [str(v).strip() for v in cells[:len(headers)]]
        values += [""] * (len(headers) - len(values))
        v = dict(zip(headers, values))
        prefix = f"Changes row {line}"
        if kind == "user-groups":
            if v['Action'] not in {'Add', 'Remove'} or v['Role'] not in {'Manager', 'Participant'}:
                raise ValueError(f"{prefix}: choose Add/Remove and Manager/Participant.")
            if v['Group Identifier Type'] not in {'Group Number', 'Group ID'} or not v['Group Identifier']:
                raise ValueError(f"{prefix}: an existing group number or ID is required.")
            if v['Group Identifier Type'] == 'Group ID':
                _decimal(v['Group Identifier'], prefix)
            person, criterion = v['Person'], v['Criterion ID']
            method, details = v.get('Selection Method', ''), v.get('Details', '')
            if method and method not in PARTICIPANT_METHODS:
                raise ValueError(f"{prefix}: choose a supported participant selection method.")
            if v['Role'] == 'Manager' and (method or details):
                raise ValueError(f"{prefix}: manager changes use only person identity fields.")
            nonperson = method not in {'', 'Person'}
            if nonperson:
                if v['Action'] != 'Add' or not details or person or criterion or v['Person Identifier Type']:
                    raise ValueError(f"{prefix}: participant rule additions require Details only; remove rules by Criterion ID.")
            elif details:
                raise ValueError(f"{prefix}: Person uses the typed Person field, not Details.")
            if v['Action'] == 'Add' and not nonperson and (not person or criterion):
                raise ValueError(f"{prefix}: additions require a person and no existing criterion ID.")
            if v['Action'] == 'Remove' and bool(person) == bool(criterion):
                raise ValueError(f"{prefix}: removals require either a person or an exact criterion ID.")
            if person and v['Person Identifier Type'] not in PERSON_TYPES:
                raise ValueError(f"{prefix}: choose the person identifier type.")
            if not person and v['Person Identifier Type']:
                raise ValueError(f"{prefix}: person identifier type requires a person value.")
            if criterion:
                _decimal(criterion, prefix)
            if v['Person Identifier Type'] == 'Person ID':
                _decimal(person, prefix)
            identity = tuple(v[k].casefold() for k in headers[1:])
        else:
            if v['Action'] not in {'Add Section', 'Add Activity', 'Remove Section'}:
                raise ValueError(f"{prefix}: only Add Section, Add Activity and Remove Section are supported.")
            if v['Path Identifier Type'] not in {'Learning Item Number', 'Learning Item ID'} or not v['Path Identifier']:
                raise ValueError(f"{prefix}: an existing learning path number or ID is required.")
            if v['Path Identifier Type'] == 'Learning Item ID':
                _decimal(v['Path Identifier'], prefix)
            ref_type, ref = v['Section Reference Type'], v['Section Reference']
            if ref_type not in {'Section Number', 'Section ID', 'New Section Key'} or not ref:
                raise ValueError(f"{prefix}: supply a section reference and its type.")
            if ref_type == 'Section ID':
                _decimal(ref, prefix)
            if v['Action'] == 'Add Section':
                if ref_type != 'New Section Key' or not v['Section Title']:
                    raise ValueError(f"{prefix}: a new section requires a local New Section Key and title.")
            elif v['Section Title']:
                raise ValueError(f"{prefix}: Section Title is only for Add Section.")
            if v['Action'] == 'Remove Section' and ref_type == 'New Section Key':
                raise ValueError(f"{prefix}: removal requires an existing section number or ID.")
            if v['Action'] == 'Add Activity':
                if v['Activity Type'] not in {'Course', 'Self-Paced', 'Event'} or v['Activity Reference Type'] not in {'Title', 'Learning Item Number'} or not v['Activity Reference']:
                    raise ValueError(f"{prefix}: choose activity type, reference type and an existing catalog activity.")
            elif any(v[k] for k in ('Activity Type', 'Activity Reference Type', 'Activity Reference')):
                raise ValueError(f"{prefix}: add activities on separate Add Activity rows.")
            identity = tuple(values)
        if identity in seen:
            raise ValueError(f"{prefix}: duplicate or conflicting change request.")
        seen.add(identity)
        requests.append({'sheet': 'Changes', 'row': line, 'action': v['Action'], 'values': v})
    if kind == 'learning-paths':
        def section_key(v):
            return tuple(v[k] for k in ('Path Identifier Type', 'Path Identifier', 'Section Reference Type', 'Section Reference'))
        additions = [section_key(r['values']) for r in requests if r['action'] == 'Add Section']
        if len(additions) != len(set(additions)):
            raise ValueError('Changes: each New Section Key must identify one section per path.')
        removed = {section_key(r['values']) for r in requests if r['action'] == 'Remove Section'}
        for r in requests:
            v = r['values']
            if r['action'] == 'Add Activity':
                if v['Section Reference Type'] == 'New Section Key' and section_key(v) not in additions:
                    raise ValueError('Changes: Add Activity must reference an Add Section row for that path.')
                if section_key(v) in removed:
                    raise ValueError('Changes: cannot add an activity to a section being removed.')
    return requests
