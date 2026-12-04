"""Resolve class names from acquired expenditure-type pages, without transport.

The caller owns destination, locale, complete collection acquisition and freshness.
Classes observed on expenditure types are mapping evidence, not an exhaustive
class domain or proof of transaction-source business eligibility.
"""
from __future__ import annotations


class ClassResolutionError(ValueError):
    pass


def resolve_expenditure_class(pages, class_name):
    """Map one business name to SystemLinkageFunction; never use static fallback."""
    if not isinstance(class_name, str) or not class_name.strip() or any(
            ord(char) < 32 for char in class_name):
        raise ClassResolutionError("Supply an expenditure class business name.")
    if not isinstance(pages, list) or not pages:
        raise ClassResolutionError("A complete destination expenditure-type read is required.")
    names = {}
    codes = {}
    next_offset = 0
    for index, page in enumerate(pages):
        if not isinstance(page, dict) or not isinstance(page.get("items"), list):
            raise ClassResolutionError("Malformed expenditure-type response.")
        items = page["items"]
        if (type(page.get("offset")) is not int or page["offset"] != next_offset or
                type(page.get("count")) is not int or page["count"] != len(items) or
                type(page.get("hasMore")) is not bool or
                page["hasMore"] != (index < len(pages) - 1)):
            raise ClassResolutionError("Expenditure-type pages are incomplete or out of sequence.")
        if page["hasMore"] and not items:
            raise ClassResolutionError("Expenditure-type pagination made no progress.")
        next_offset += len(items)
        for row in items:
            if not isinstance(row, dict):
                raise ClassResolutionError("Malformed expenditure-type class mapping.")
            name = row.get("SystemLinkageFunctionName")
            code = row.get("SystemLinkageFunction")
            for value in (name, code):
                if not isinstance(value, str) or not value.strip() or any(
                        ord(char) < 32 for char in value):
                    raise ClassResolutionError("Missing or malformed expenditure-type class mapping.")
            key = name.strip().casefold()
            if ((key in names and names[key][1] != code) or
                    (code in codes and codes[code] != key)):
                raise ClassResolutionError("Conflicting expenditure class mappings require resolution.")
            names.setdefault(key, (name, code))
            codes[code] = key
    match = names.get(class_name.strip().casefold())
    if match is None:
        raise ClassResolutionError(
            "Class mapping unresolved: absence on expenditure types does not establish an invalid class.")
    return {"business_meaning": match[0], "native_field": "SystemLinkageFunction",
            "native_value": match[1]}
