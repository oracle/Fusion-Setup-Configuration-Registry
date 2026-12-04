"""Writable projections for Configuration API replacement payloads."""
from copy import deepcopy

from task_orchestration import WorkflowBlocked


def writable_translations(value):
    if not isinstance(value, list):
        raise WorkflowBlocked("Complete baseline translations are required before replacement.")
    result = []
    languages = set()
    for item in value:
        if (not isinstance(item, dict) or any(
                not isinstance(item.get(key), str) or not item[key].strip()
                for key in ("language", "name"))):
            raise WorkflowBlocked("Translations require nonblank language and name.")
        if item["language"].casefold() in languages:
            raise WorkflowBlocked("Translation languages must be unique.")
        languages.add(item["language"].casefold())
        result.append({key: item[key] for key in ("language", "name")})
    return result


def preserve_replacement_fields(body, baseline, fields):
    """Missing arrays are an incomplete projection; omitted organization is null."""
    if not isinstance(baseline, dict):
        raise WorkflowBlocked("Complete current-state object is required before replacement.")
    for field in fields:
        if field in body:
            continue
        value = baseline.get(field)
        if field == "translations":
            value = writable_translations(value)
            # English translation determines the base name on write.
            for item in value:
                if item["language"].casefold() == "en" or item["language"].casefold().startswith("en-"):
                    item["name"] = body.get("name", body.get("workZoneName", item["name"]))
            if value and not any(v["language"].casefold() == "en" or v["language"].casefold().startswith("en-") for v in value):
                value.append({"language": "en", "name": body.get("name", body.get("workZoneName"))})
        elif field == "shapes":
            if not isinstance(value, list) or any(not isinstance(v, str) or not v or len(v) > 50 for v in value):
                raise WorkflowBlocked("Complete baseline shapes are required before replacement.")
        elif field == "organization":
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise WorkflowBlocked("Baseline organization must be a label or null.")
        body[field] = deepcopy(value)


def translation_state(value):
    """Canonical read-back comparison ignores response-only language metadata."""
    try:
        return sorted(writable_translations(value), key=lambda item: item["language"])
    except WorkflowBlocked:
        return None
