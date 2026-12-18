"""Pure assessment of an already resolved ADF REST parent registration.

Metadata is supplied by data_loader_metadata; no transport or mutation route.
The caller separately validates the target collection's POST Describe action.
"""


def resolve_parent_post(schema, registration, discriminator, rest_context):
    if rest_context not in ("ORA_HCM_REST", "ORA_FSCM_REST"):
        raise ValueError("Unsupported REST service context.")
    if (registration.get("ObjectType") != "ADF_REST"
            or registration.get("BusObjTopDiscriminator") != discriminator
            or str(registration.get("BusinessObjectId")) != str(schema.business_object_id)):
        raise ValueError("Registration must identify the exact ADF REST parent and schema identity.")
    component = schema.components.get(discriminator, {})
    if (component.get("BusObjFileDiscriminator") != discriminator
            or component.get("ParentBusObjFileDiscriminator") not in (None, "")
            or component.get("SupportedActionsCode") not in ("MERGE", "MERGE_DELETE")):
        raise ValueError("Root component does not establish create-capable MERGE support.")
    section = schema.sections_by_discriminator.get(discriminator)
    action = [a for a in schema.attributes.get(discriminator, ()) if a.get("AttributeName") == "RestAction"]
    # ADF REST adds RestAction as an internal loader control (MdmVo), not
    # a resource payload attribute. The published template is authoritative
    # for this column; the public business-attribute collection may omit it.
    if section is None or list(section.attribute_names).count("RestAction") != 1:
        raise ValueError("Registered template must expose exactly one RestAction column.")
    if len(action) > 1:
        raise ValueError("Registered attribute metadata contains duplicate RestAction rows.")
    return {"registration_id": str(schema.business_object_id), "resource": discriminator,
            "rest_action": "POST", "loader_record_action": "MERGE", "rest_context": rest_context,
            "context_source": "caller-validated resource service base",
            "subtype_scope": "shared parent registration; subtype validated against target lookup"}
