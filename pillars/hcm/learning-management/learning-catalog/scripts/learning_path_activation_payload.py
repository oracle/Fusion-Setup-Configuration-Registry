"""Prepare a sparse Learning Path activation row; no reads, writes or approval.

The caller supplies current owner metadata and an exact identity snapshot.
Preparation does not validate graph, content, grants, freshness or Task Hook.
"""
from collections import Counter

ROOT = "learningPaths"
FIELDS = ("learningItemNumber", "learningItemStatus",
          "learningItemSupportedLanguages", "effectiveOf", "RestAction")
UPDATE_CONTEXT = "RangeMode=UPDATE"


def mapping(schema, registration, describe):
    """Require owner-generated columns and writable root PATCH attributes."""
    root = describe.get("Resources", {}).get(ROOT, {})
    component = schema.components.get(ROOT, {})
    section = schema.sections_by_discriminator.get(ROOT)
    columns = list(section.attribute_names) if section else []
    attributes = root.get("attributes", [])
    counts = Counter(a.get("name") for a in attributes)
    attrs = {a.get("name"): a for a in attributes}
    registered = schema.attributes.get(ROOT, [])
    keys = [a for a in registered if a.get("AttributeName") == "learningItemNumber"]
    if (schema.discriminator != ROOT or schema.schema_source != "UCM_TEMPLATE"
            or registration.get("ObjectType") != "ADF_REST"
            or registration.get("BusObjTopDiscriminator") != ROOT
            or str(registration.get("BusinessObjectId")) != str(schema.business_object_id)
            or component.get("BusObjFileDiscriminator") != ROOT
            or component.get("ParentBusObjFileDiscriminator") not in (None, "")
            or component.get("SupportedActionsCode") not in ("MERGE", "MERGE_DELETE")
            or any(columns.count(name) != 1 for name in FIELDS)
            or len(keys) != 1 or keys[0].get("AttributeType") != "ORA_USER_KEY"
            or not any(a.get("method") == "PATCH" and a.get("name") == "update"
                       for a in root.get("item", {}).get("actions", []))):
        raise ValueError("Current root registration/template must establish the exact activation PATCH mapping")
    for name in ("learningItemStatus", "learningItemSupportedLanguages"):
        a = attrs.get(name, {})
        if (counts[name] != 1 or a.get("type") != "string"
                or a.get("updatable") is not True or a.get("allowChanges") != "always"
                or sum(r.get("AttributeName") == name for r in registered) != 1):
            raise ValueError("Activation field is not uniquely mapped and writable: " + name)
    return [name for name in columns if name in FIELDS]


def _text(value, label, maximum):
    if (not isinstance(value, str) or not value.strip() or len(value) > maximum
            or any(c in value for c in ("|", "\r", "\n", "\x00"))):
        raise ValueError(label + " must be nonempty supported literal text")
    return value


def prepare_row(number, current, schema, registration, describe, *, languages=None):
    """Use an exact existing number; preserve languages unless explicitly supplied.

    An Active snapshot returns no loader rows. A language change on an Active
    path is a separate update, rather than an activation replay.
    """
    number = _text(number, "Existing Learning Path number", 2000)
    identifier = current.get("learningItemId")
    if (current.get("learningItemNumber") != number
            or current.get("learningItemType") != "ORA_SPECIALIZATION"
            or isinstance(identifier, bool) or not str(identifier).isdigit()
            or int(identifier) <= 0):
        raise ValueError("Resolve one exact existing Learning Path and its generated identity")
    old_languages = current.get("learningItemSupportedLanguages")
    if current.get("learningItemStatus") == "ORA_ACTIVE":
        if languages is not None and languages != old_languages:
            raise ValueError("Path is already Active; a requested language change needs a separate update")
        return {"status": "already_active", "loader_rows": {}, "execution_approval_ready": False}
    if current.get("learningItemStatus") != "ORA_DRAFT":
        raise ValueError("This preparation supports only Draft to Active")
    columns = mapping(schema, registration, describe)
    values = {"learningItemNumber": number, "learningItemStatus": "ORA_ACTIVE",
              "effectiveOf": UPDATE_CONTEXT, "RestAction": "PATCH"}
    selected = languages if languages is not None else old_languages
    if selected is not None:
        selected = _text(selected, "Supported languages", 255)
        codes = selected.split(",")
        if any(not c.strip() for c in codes) or len(set(c.strip() for c in codes)) != len(codes):
            raise ValueError("Supported languages must contain distinct nonempty comma-separated codes")
        values["learningItemSupportedLanguages"] = selected
    row = {name: values[name] for name in columns if name in values}
    return {"status": "payload_prepared", "operation": "activate",
            "loader_rows": {ROOT: [row]}, "execution_approval_ready": False,
            "required_checks": ["fresh_identity_and_metadata", "activation_access",
                                "complete_graph_and_content_readiness", "enabled_status_and_transition",
                                "supported_language_values", "assignment_impact_and_reconciliation",
                                "immutable_artifact_and_task_hook", "exact_artifact_approval"]}
