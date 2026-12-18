"""Potential Assessment-only owner binding and post-generation checks; no I/O or Fusion calls."""
from copy import deepcopy


class OwnerHandoffError(ValueError):
    """An owner could not be carried safely into a new assessment."""


def _owner(value):
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise OwnerHandoffError("A nonblank, exact target-validated OwnerPersonNumber is required.")
    if any(char in value for char in ("|", "\r", "\n")):
        raise OwnerHandoffError("OwnerPersonNumber cannot contain a DAT delimiter or line break.")
    return value


def _bind(attributes, owner):
    if not isinstance(attributes, dict):
        raise OwnerHandoffError("Questionnaire attributes must be an object.")
    current = attributes.get("OwnerPersonNumber")
    if current not in (None, "", owner):
        raise OwnerHandoffError("OwnerPersonNumber conflicts with the validated owner; no replacement made.")
    attributes["OwnerPersonNumber"] = owner


def bind_owner(specification, validated_owner_person_number):
    """Copy a create specification, preserving the verified owner even for PrivacyFlag=N.

    The caller must perform current target identity/permission checks first.
    Supports the approved business specification and the downstream canonical records.
    Reapply to canonical records before render_sections are normalized; never patch a DAT.
    """
    owner = _owner(validated_owner_person_number)
    if not isinstance(specification, dict):
        raise OwnerHandoffError("The approved specification must be an object.")
    intent = specification.get("intent", specification.get("requested_operation"))
    if intent != "create":
        raise OwnerHandoffError("Owner binding is create-only; preserve the existing update contract.")
    result = deepcopy(specification)
    if "render_sections" in result:
        raise OwnerHandoffError("Bind owner before render normalization; regenerate the row plan and receipt.")
    _bind(result, owner)
    if "records" in result:
        records = result["records"]
        if not isinstance(records, list) or len(records) != 1:
            raise OwnerHandoffError("A Potential Assessment handoff must contain one Questionnaire root.")
        _bind(records[0].get("attributes"), owner)
        for section in records[0].get("sections", []):
            for question in section.get("questions", []):
                if question.get("mode") in ("direct", "direct-text"):
                    _bind(question.get("attributes"), owner)
    return result


def verify_candidate_owner(content, validated_owner_person_number, *, direct_question_codes=()):
    """Read returned DAT bytes without editing them; reject dropped or mismatched owner values.

    Pass all new direct QuestionCode values from the approved specification.
    This supplements, and never replaces, Questionnaire serialization and Core validation.
    Returns counts only so no worker identifier leaks into a diagnostic receipt.
    """
    owner = _owner(validated_owner_person_number)
    try:
        lines = content.decode("utf-8-sig").splitlines()
    except (AttributeError, UnicodeDecodeError) as exc:
        raise OwnerHandoffError("Expected the returned UTF-8 DAT bytes.") from exc
    wanted = set(direct_question_codes)
    headers, found, roots = {}, set(), 0
    for line in lines:
        cells = line.split("|")
        if cells[0] == "METADATA" and len(cells) > 2:
            names = [name.split("=", 1)[0] for name in cells[2:]]
            if cells[1] in headers or len(names) != len(set(names)):
                raise OwnerHandoffError("Duplicate DAT component or column; require downstream validation.")
            headers[cells[1]] = names
        elif cells[0] == "MERGE" and len(cells) > 2:
            names = headers.get(cells[1])
            if names is None or len(names) != len(cells[2:]):
                raise OwnerHandoffError("DAT metadata/value mismatch; require downstream regeneration.")
            values = dict(zip(names, cells[2:]))
            is_root = cells[1] == "Questionnaire"
            is_direct = cells[1] == "Question" and values.get("QuestionCode") in wanted
            if is_root or is_direct:
                if values.get("OwnerPersonNumber") != owner:
                    raise OwnerHandoffError("Returned DAT owner is absent, blank, or differs from the validated owner.")
                if is_root:
                    roots += 1
                else:
                    found.add(values["QuestionCode"])
    if roots != 1 or found != wanted:
        raise OwnerHandoffError("Returned DAT does not contain the approved root and all direct questions.")
    return {"status": "passed", "questionnaire_rows": roots, "direct_questions_checked": len(found)}
