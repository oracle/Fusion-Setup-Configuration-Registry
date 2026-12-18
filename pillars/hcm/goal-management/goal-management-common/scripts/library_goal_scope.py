"""Resolve a Library Goal Business Unit from complete, fresh LOV read pages.

Pure local validation; the owner supplies metadata and Core REST read results.
No external reads, mutations, fallback provider selection or invented IDs.
"""
from hdl_dat_validator import HdlDatValidationError, require_reference


def resolve_business_unit(name, pages, *, environment, evidence,
                          name_field, id_field, advertised_fields):
    if not isinstance(name, str) or not name.strip():
        raise HdlDatValidationError("BUSINESS_UNIT_NAME_REQUIRED")
    if (not isinstance(name_field, str) or not isinstance(id_field, str)
            or name_field == id_field
            or not {name_field, id_field} <= set(advertised_fields)):
        raise HdlDatValidationError("BUSINESS_UNIT_METADATA_REQUIRED")
    require_reference({"environment": environment, "evidenceSources": {"lov": evidence}}, "lov")
    if evidence.get("resource") != "hcmBusinessUnitsLOV":
        raise HdlDatValidationError("BUSINESS_UNIT_LOV_REQUIRED")
    if not isinstance(pages, list) or not pages:
        raise HdlDatValidationError("BUSINESS_UNIT_PAGES_REQUIRED")
    matches, offset = [], 0
    for index, page in enumerate(pages):
        if not isinstance(page, dict):
            raise HdlDatValidationError("BUSINESS_UNIT_PAGE_INVALID")
        items = page.get("items")
        if (not isinstance(items, list) or any(not isinstance(item, dict) for item in items)
                or type(page.get("offset")) is not int or page["offset"] != offset
                or type(page.get("hasMore")) is not bool
                or page["hasMore"] != (index < len(pages) - 1)
                or page["hasMore"] and not items):
            raise HdlDatValidationError("BUSINESS_UNIT_PAGINATION_INCOMPLETE")
        offset += len(items)
        matches.extend(item for item in items if item.get(name_field) == name.strip())
    if len(matches) != 1:
        raise HdlDatValidationError("BUSINESS_UNIT_EXACT_MATCH_REQUIRED: " + str(len(matches)))
    value = matches[0].get(id_field)
    if isinstance(value, bool) or not isinstance(value, (int, str)) or not str(value).isdigit() or int(value) <= 0:
        raise HdlDatValidationError("BUSINESS_UNIT_ID_INVALID")
    value = int(value)
    proof = dict(evidence, values={"BusinessUnitId": value}, matchedName=name.strip())
    return {"BusinessUnitId": value, "evidence": proof}
