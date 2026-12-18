"""Offline validation for an explicitly selected UI/FSCR submission comparison.

This controlled variant adds the freshly resolved parent routing key to an
Override Usage Create DAT. End Date delegates to the promoted standard profile;
it adds no field and requires no controlled-proof selection or manual proof.
Neither path authorizes a load or establishes a live operation's outcome.
"""

import registered_child_contract as base


def _validate_selection(profile, values, registration):
    base.require(profile in {"create_override_usage", "end_date_override_usage"},
                 "SUBMISSION_CONTROL_PROFILE_INVALID")
    # Validate the complete current candidate hierarchy, including its unchanged
    # Create route. This does not select End Date for the Create data row.
    base.validate_registration(registration, "end_date_override_usage")
    if profile == "end_date_override_usage":
        base._validate_override_usage_end_date_route(values)
        return
    base.require(values.get("controlled_submission_route_proof") is True,
                 "SUBMISSION_CONTROL_NOT_SELECTED")
    route = registration.get("explicit_parent_routing", {})
    base.require(
        "ValueDefnId" in registration["override_usage"]["template_fields"]
        and route.get("attribute_map_key_reference_type") == "FOREIGN_KEY"
        and route.get("payload_evidence") == "verified_manual_loader_batch"
        and route.get("omitted_from_payload") is True,
        "EXPLICIT_PARENT_ROUTE_UNPROVEN",
    )
    receipt = values.get("parent_route_receipt", {})
    base.require(receipt.get("current") is True
                 and receipt.get("pagination_complete") is True,
                 "PARENT_ROUTE_UNRESOLVED")
    for field in ("value_definition_id", "allowed_override_id",
                  "legislative_data_group_id"):
        base.require(base._identifier(values.get(field))
                     == base._identifier(receipt.get(field)),
                     "PARENT_ROUTE_MISMATCH")
    start = base._iso_date(values.get("effective_start_date"))
    parent_start = base._iso_date(receipt.get("effective_start_date"))
    parent_end = base._iso_date(receipt.get("effective_end_date"))
    base.require(parent_start <= start <= parent_end, "PARENT_RANGE_MISMATCH")
    if profile == "create_override_usage":
        base.require(not values.get("controlled_ancestor_date_proof", False),
                     "SUBMISSION_CONTROL_PROFILE_INVALID")
        shape = values.get("override_usage_create_shape")
        base.require(isinstance(shape, dict)
                     and shape == registration.get("override_usage_create_shape")
                     and shape.get("schema_fingerprint")
                     == registration.get("schema_fingerprint"),
                     "VALUE_SET_CONTRACT_UNRESOLVED")
        base.require(base._iso_date(values.get("effective_end_date")) <= parent_end,
                     "PARENT_RANGE_MISMATCH")


def render_dat(profile, values, registration):
    """Render one routing-key extension of the ordinary validated DAT."""
    _validate_selection(profile, values, registration)
    if profile == "end_date_override_usage":
        return base.render_dat(profile, values)
    lines = base.render_dat(profile, values).splitlines()
    header, row = lines[2].split("|"), lines[3].split("|")
    position = header.index("effectiveOf") if profile == "create_override_usage" else len(header)
    header.insert(position, "ValueDefnId")
    row.insert(position, base._identifier(values["value_definition_id"]))
    lines[2], lines[3] = "|".join(header), "|".join(row)
    return "\n".join(lines) + "\n"


def validate_dat(text, profile, values, registration):
    """Require the exact single-row comparison source; never relax base rules."""
    base.require(text == render_dat(profile, values, registration),
                 "SUBMISSION_CONTROL_DAT_MISMATCH")
    if profile == "end_date_override_usage":
        return base.validate_dat(text, profile, values)
    return {"status": "PASS", "profile": profile, "rows": 1,
            "scope": "offline_only", "executable": True, "controlled_proof_only": True,
            "runtime_verified": False, "explicit_parent_routing": True}
