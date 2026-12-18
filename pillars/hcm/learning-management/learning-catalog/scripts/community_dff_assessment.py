"""Read-only interpretation of a deployed DFF resource's full REST Describe.

The caller owns the standard authenticated GET and passes its response. This
helper never exports, deploys, changes setup, or writes a business object.
"""


def assess(payload, parent, child, values, *, inherited_fields=()):
    root = (payload or {}).get("Resources", {}).get(parent, {})
    node = root.get("children", {}).get(child)
    if not isinstance(node, dict) or not isinstance(node.get("attributes"), list):
        raise ValueError("Full deployed DFF child Describe is unavailable; absence is not proof of no required segments.")
    attrs = node["attributes"]
    if any(not isinstance(a, dict) or not a.get("name") for a in attrs):
        raise ValueError("DFF attributes are incomplete.")
    by_name = {a["name"]: a for a in attrs}
    if len(by_name) != len(attrs):
        raise ValueError("DFF metadata has duplicate segment names.")
    context = by_name.get("__FLEX_Context", {})
    selected = values.get("__FLEX_Context", context.get("defaultValue"))
    if selected or context.get("hasDefaultValueExpression"):
        raise ValueError("Selected/defaulted DFF context needs context-specific Describe assessment before preparation.")
    segments = {}
    required = []
    for name, attr in by_name.items():
        properties = attr.get("properties", {})
        if name in inherited_fields or name == "__FLEX_Context_DisplayValue":
            continue
        if name == "__FLEX_Context":
            if attr.get("mandatory") or attr.get("inputRequired"):
                required.append(name)
            continue
        if not properties.get("FND_ACFF_SegmentName"):
            raise ValueError("Unclassified DFF attribute requires owner mapping: " + name)
        if properties.get("FND_ACFF_IsGlobal") not in ("true", True):
            raise ValueError("DFF segment context applicability is unresolved: " + name)
        if type(attr.get("mandatory")) is not bool:
            raise ValueError("DFF segment requiredness is missing: " + name)
        segments[name] = {"required": attr["mandatory"] or attr.get("inputRequired") is True,
                          "type": attr.get("type"), "maxLength": properties.get("FND_ACFF_MaximumLength", attr.get("maxLength"))}
        if segments[name]["required"] and attr.get("defaultValue") is None:
            required.append(name)
    unknown = set(values) - set(segments) - {"__FLEX_Context"}
    if unknown:
        raise ValueError("Custom fields are absent from the deployed DFF context: " + ", ".join(sorted(unknown)))
    return {"context": "global", "segments": segments, "required_segments": required,
            "missing_required": [n for n in required if values.get(n) in (None, "")],
            "inherited_fields": sorted(set(inherited_fields) & by_name.keys())}
