"""Plan approved-scope lookup type and deployed DFF changes without calling Fusion."""

import argparse
from hashlib import sha256
import json
from urllib.parse import parse_qs, unquote, urlsplit

from milestone_package import (
    CODE_FIELDS, LOOKUP, TASK, MilestoneError, compare, nonblank, plan, plan_bulk_create,
    project_artifacts, read_snapshot, request_values, require,
)


TYPE_PATH = f"/fscmRestApi/resources/11.13.18.05/standardLookups/{LOOKUP}"
DESCRIBE_PATH = "/fscmRestApi/resources/11.13.18.05/standardLookups/describe"
CONTEXT = "__FLEX_Context"
CONTEXT_SCHEMA = "standardLookups.lookupCodes.lookupsDFF"
PARENT_VALUE_FIELDS = ("LookupType", "Meaning", "Description", "ModuleId",
                       "CustomizationLevel", "RestAccessSecured")
BAD_INPUT = "MILESTONE_INVALID_INPUT"
BAD_METADATA = "MILESTONE_REST_METADATA_UNVERIFIED"
BAD_DFF = "MILESTONE_DFF_UNVERIFIED"
BASELINE_CHANGED = "MILESTONE_BASELINE_CHANGED"


def origin_key(url):
    parts = urlsplit(url)
    require(parts.scheme == "https" and parts.hostname and parts.username is None
            and parts.password is None and not parts.fragment, BAD_METADATA,
            "Use a verified HTTPS Fusion origin and server-issued links.")
    return parts.hostname, parts.port or 443


def links_of(resource):
    return resource.get("links") or resource.get("@context", {}).get("links", [])


def self_link(resource, origin, failure):
    matches = [link["href"] for link in links_of(resource)
               if link.get("rel") == "self" and nonblank(link.get("href"))]
    require(len(matches) == 1 and origin_key(matches[0]) == origin, failure,
            "Resolve one same-origin self link from the Fusion response.")
    return urlsplit(matches[0])


def require_patch(schema):
    require(any(action.get("method") == "PATCH" and action.get("name") == "update"
                for action in schema.get("item", {}).get("actions", [])), BAD_METADATA,
            "Fusion did not advertise an item update for the selected resource.")


def parent_plan(request, parent, raw_parent, schema, origin):
    fields = {"meaning": "Meaning", "description": "Description"}
    require(request.keys() <= {"operation", "lookup_type", *fields}, BAD_INPUT,
            "A lookup type update accepts Meaning and Description for the delivered type.")
    intended = {column: request[key] for key, column in fields.items() if key in request}
    require(intended and all(value is None or isinstance(value, str) for value in intended.values())
            and ("Meaning" not in intended or nonblank(intended["Meaning"])), BAD_INPUT,
            "Supply a nonblank Meaning or a Description value for the delivered type.")
    if intended.get("Description") == "":
        intended["Description"] = None
    current = {key: parent[key] for key in PARENT_VALUE_FIELDS}
    body = {key: value for key, value in intended.items() if current[key] != value}
    if not body:
        return {"base_request": None, "rest_patch": None}
    require_patch(schema)
    attributes = {a["name"]: a for a in schema["attributes"]}
    require(all(attributes.get(key, {}).get("updatable") is True
                and attributes[key].get("type") == "string"
                and (body[key] is not None or attributes[key].get("mandatory") is False
                     and attributes[key].get("nullable") is not False)
                for key in body), BAD_METADATA, "Verify writable text metadata for the requested type fields.")
    target = self_link(raw_parent, origin, BAD_METADATA)
    require(unquote(target.path) == TYPE_PATH and not target.query, BAD_METADATA,
            "The returned type link does not identify the delivered lookup type.")
    return {"base_request": None, "rest_patch": {"path": target.path, "body": body,
                                                "before": current, "expected": {**current, **body}}}


def dff_item(collection, code, origin):
    require(isinstance(collection, dict), BAD_DFF,
            "Supply the DFF collection for the exact saved code.")
    rows = collection.get("items")
    require(collection.get("hasMore") is False and collection.get("offset") == 0
            and collection.get("count") == 1 and isinstance(rows, list) and len(rows) == 1,
            BAD_DFF, "Read the complete DFF collection for the exact saved code.")
    row = rows[0]
    require(isinstance(row, dict), BAD_DFF, "The saved DFF item is malformed.")
    key = (row.get("LookupType"), row.get("LookupCode"),
           str(row.get("ViewApplicationId")), str(row.get("SetId")))
    require(key == (LOOKUP, code, "0", "0") and CONTEXT in row, BAD_DFF,
            "The returned DFF item identity or context field is unverified.")
    target = self_link(row, origin, BAD_DFF)
    parent_path, _, item_key = unquote(target.path).rpartition("/")
    require(parent_path == f"{TYPE_PATH}/child/lookupCodes/{code}/child/lookupsDFF"
            and item_key not in ("", ".", "..") and not target.query, BAD_DFF,
            "The returned DFF link does not belong to the exact saved lookup code.")
    return row, target.path


def dff_schema_for(context, base, evidence, origin):
    if context is None:
        return base
    mapping_link = base.get("subtypes", {}).get("mapping", {}).get("$ref", "")
    mapping_location = urlsplit(mapping_link)
    require(origin_key(mapping_link) == origin and mapping_location.path == DESCRIBE_PATH
            and parse_qs(mapping_location.query) == {"polymorphicType": [CONTEXT_SCHEMA]}, BAD_METADATA,
            "Resolve the deployed context mapping advertised by Fusion.")
    context_link = evidence.get("context_mapping", {}).get(context, {}).get("$ref", "")
    require(nonblank(context_link), BAD_METADATA, "The requested context is absent from deployed metadata.")
    schema = evidence.get("context_schemas", {}).get(context, {})
    target = self_link(schema, origin, BAD_METADATA)
    reference = urlsplit(context_link)
    require(origin_key(context_link) == origin and reference.path == target.path == DESCRIBE_PATH
            and parse_qs(target.query) == parse_qs(reference.query) ==
            {"polymorphicType": [f"{CONTEXT_SCHEMA}:{context}"]}, BAD_METADATA,
            "The context schema must match the exact returned Fusion describe reference.")
    return schema


def segment_fields(attributes):
    return {a["name"] for a in attributes if a.get("properties", {}).get("FND_ACFF_SegmentName")}


def writable_text_segment(attribute):
    return (attribute.get("updatable") is True and attribute.get("type") == "string"
            and attribute["properties"].get("FND_ACFF_ValueSetInfo", "").endswith("#FORMAT_ONLY"))


def optional_segment(attribute):
    return attribute.get("mandatory") is False and attribute.get("nullable") is not False


def dff_changes(intent, current, schema, evidence, origin, *, allow_context_clear):
    require(isinstance(intent, dict) and intent, BAD_INPUT, "Supply the deployed DFF labels or API names and values.")
    require(not ({CONTEXT, "Context Segment"} <= intent.keys()), BAD_INPUT,
            "Supply Context Segment once.")
    prior_context = current.get(CONTEXT)
    chosen = intent.get(CONTEXT, intent.get("Context Segment", prior_context))
    if CONTEXT in intent or "Context Segment" in intent:
        require(nonblank(chosen) or (chosen is None and allow_context_clear), BAD_INPUT,
                "Supply an exact deployed context code or null to clear the context during an update.")
    selected = dff_schema_for(chosen, schema, evidence, origin)
    attributes = selected["attributes"]
    segments = [a for a in attributes if a.get("properties", {}).get("FND_ACFF_SegmentName")]
    context_changed = prior_context != chosen
    original_attributes = attributes
    if context_changed:
        try:
            original_attributes = dff_schema_for(prior_context, schema, evidence, origin)["attributes"]
        except MilestoneError as error:
            raise MilestoneError(BAD_DFF, "Resolve the saved context before changing it.") from error
    original_fields = segment_fields(original_attributes)
    require(not current or original_fields <= current.keys(), BAD_DFF,
            "Read the current DFF item with all deployed segment values before proposing a change.")
    retained_fields = original_fields
    if context_changed:
        retained_fields = segment_fields(schema["attributes"])
        require(retained_fields <= original_fields & segment_fields(attributes), BAD_METADATA,
                "Verify the same global DFF fields in the saved and requested contexts.")
        populated = sorted(field for field in original_fields - retained_fields
                           if current.get(field) not in (None, ""))
        if populated:
            clearable = {attribute["name"] for attribute in original_attributes
                         if attribute.get("name") in populated
                         and writable_text_segment(attribute) and optional_segment(attribute)}
            message = f"Changing the context would hide populated DFF values: {', '.join(populated)}. "
            if clearable == set(populated):
                message += ("Do you want to clear the listed fields before changing the context? "
                            "Request a field-only clear first and verify it before planning the context change.")
            else:
                cannot_clear = ", ".join(field for field in populated if field not in clearable)
                message += f"Keep the current context. Fusion metadata does not permit clearing {cannot_clear}."
            raise MilestoneError(BAD_DFF, message)
    before = {key: current[key] for key in sorted(original_fields | {CONTEXT}) if key in current}
    retained = {key: before[key] for key in sorted(retained_fields | {CONTEXT}) if key in before}
    values = {}
    for name, value in intent.items():
        if name in (CONTEXT, "Context Segment"):
            context_field = next((a for a in attributes if a.get("name") == CONTEXT), {})
            require(context_field.get("updatable") is True, BAD_METADATA,
                    "Fusion did not advertise a writable Context Segment.")
            if chosen is None:
                require(context_field.get("mandatory") is False and context_field.get("nullable") is not False,
                        BAD_METADATA, "Fusion did not advertise an optional Context Segment.")
            values[CONTEXT] = chosen
            continue
        matches = [a for a in segments if name in
                   (a.get("name"), a.get("title"), a["properties"]["FND_ACFF_SegmentName"])]
        require(len(matches) == 1, BAD_METADATA, f"Resolve one deployed DFF segment for {name}.")
        attribute = matches[0]
        field = attribute["name"]
        properties = attribute["properties"]
        require(field not in values, BAD_INPUT, f"Supply {field} once.")
        require(writable_text_segment(attribute),
                BAD_METADATA, f"{name} requires a writable format-only text segment.")
        if value == "":
            value = None
        require(isinstance(value, str) or (value is None and optional_segment(attribute)), BAD_INPUT,
                f"Supply a text value or an allowed clear for {name}.")
        limits = [int(length) for length in (attribute.get("maxLength"), properties.get("FND_ACFF_MaximumLength"))
                  if str(length).isdigit() and int(length) > 0]
        require(value is None or limits and len(value) <= min(limits), BAD_INPUT,
                f"Use a value that fits the verified deployed length of {name}.")
        values[field] = value
    for attribute in segments:
        field = attribute["name"]
        require(attribute.get("mandatory") is not True or nonblank(values.get(field, retained.get(field))),
                BAD_INPUT, f"Supply the required deployed segment {field}.")
    body = {key: value for key, value in values.items() if key not in retained or retained[key] != value}
    return body, before, {**retained, **values}


def code_plan(request, rows, schema, evidence, origin, *, saved_dff):
    base = {key: value for key, value in request.items() if key != "dff"}
    op, code = base.get("operation"), base.get("code")
    require(op in ("create", "update") and nonblank(code) and not any(c.isspace() for c in code), BAD_INPUT,
            "Supply create or update and one exact code without spaces for the DFF route.")
    require("dff" in request, BAD_INPUT, "Use the native workflow for ordinary milestone code fields.")
    needs_base = op == "create" or bool(base.keys() - {"operation", "lookup_type", "code"})
    if needs_base:
        _, values = request_values(base)
        needs_base = plan(op, values, rows)[0] == "PLANNED"
    if code not in rows:
        require(op == "create", "MILESTONE_CODE_NOT_FOUND", "Resolve the exact saved milestone for the DFF update.")
        current, path = {}, None
    else:
        current, path = dff_item(saved_dff, code, origin)
    require_patch(schema)
    body, before, expected = dff_changes(request["dff"], current, schema, evidence, origin,
                                         allow_context_clear=op == "update")
    require(op != "create" or code not in rows or not body, "MILESTONE_CODE_CONFLICT",
            "The existing code has different DFF values. Request an explicit update.")
    result = {
        "base_request": base if needs_base else None,
        "pending_dff": {"operation": "update", "code": code, "dff": request["dff"]} if needs_base else None,
        "dff_before_base": before if needs_base and current else None,
        "current_dff": before if current else None,
        "planned_dff": expected,
        "rest_patch": None if needs_base or not body else {
            "path": path, "body": body, "before": before, "expected": expected,
        },
    }
    return result, before, expected


def bulk_dff_plan(request, rows, schema, evidence, origin):
    requested = request.get("rows")
    require(isinstance(requested, list) and requested, BAD_INPUT, "Supply a nonempty list of milestone rows.")
    native_rows = [
        {key: value for key, value in row.items() if key != "dff"} if isinstance(row, dict) else row
        for row in requested
    ]
    intended, new_rows, _ = plan_bulk_create({**request, "rows": native_rows}, rows)
    require(any("dff" in row for row in requested), BAD_INPUT,
            "Use the native workflow for a batch of ordinary milestone code fields.")
    collections = evidence.get("dff_collections_by_code", {})
    require(isinstance(collections, dict), BAD_DFF, "Supply saved DFF collections keyed by exact milestone code.")

    previews = []
    for index, (row, native_row) in enumerate(zip(requested, native_rows), 1):
        code = row["code"]
        current = {field: rows[code][field] for field in CODE_FIELDS} if code in rows else None
        base_request = {"operation": "create", **native_row}
        preview = {
            "code": code,
            "current_native": current,
            "planned_native": intended[code],
            "base_request": base_request if code in new_rows else None,
            "pending_dff": None,
            "rest_patch": None,
        }
        if "dff" in row:
            dff_request = {**base_request, "dff": row["dff"]}
            try:
                proposal, before, expected = code_plan(
                    dff_request, rows, schema, evidence, origin, saved_dff=collections.get(code)
                )
            except MilestoneError as error:
                raise MilestoneError(error.code, f"Row {index}: {error}") from error
            except (ValueError, KeyError, AttributeError, TypeError) as error:
                raise MilestoneError(BAD_METADATA, f"Row {index}: The deployed DFF evidence is malformed.") from error
            preview.update(pending_dff=proposal["pending_dff"], rest_patch=proposal["rest_patch"],
                           current_dff=before if current is not None else None, planned_dff=expected)
        preview["status"] = "PLANNED" if preview["base_request"] or preview["rest_patch"] else "ALREADY_MATCHES"
        previews.append(preview)
    status = "PLANNED" if any(row["status"] == "PLANNED" for row in previews) else "ALREADY_MATCHES"
    return {"status": status, "rows": previews,
            "base_request": {**request, "rows": native_rows} if new_rows else None}


def describe_schema(evidence, environment, origin):
    require(evidence.get("environment") == environment, BAD_METADATA,
            "Bind REST evidence to the selected environment and origin.")
    schema = evidence["describe"]["Resources"]["standardLookups"]
    describe = self_link(schema, origin, BAD_METADATA)
    require(describe.path == DESCRIBE_PATH and not describe.query, BAD_METADATA,
            "Use the live standardLookups describe response.")
    return schema


def child_schema(schema):
    return schema["children"]["lookupCodes"]["children"]["lookupsDFF"]


def intent_digest(request, baseline, evidence, origin):
    bound = json.dumps([request, baseline, evidence, origin], sort_keys=True, separators=(",", ":"))
    return sha256(bound.encode()).hexdigest()


def approved_patches(checkpoint, binding, codes):
    items = checkpoint.get("patches")
    require(all(checkpoint.get(key) == value for key, value in binding.items())
            and checkpoint.get("status") == "DFF_PENDING" and isinstance(items, list) and items,
            BAD_INPUT, "Use the approved pending DFF plan for this exact task, environment and intent.")
    patches = {}
    for item in items:
        code = item.get("code")
        require(set(item) == {"code", "path", "before", "body", "expected"}
                and code in codes and code not in patches and nonblank(item.get("path"))
                and all(isinstance(item.get(key), dict) for key in ("before", "body", "expected"))
                and item["body"] and matches(item["expected"], item["body"]), BAD_INPUT,
                "Use one approved item update for each exact planned code.")
        patches[code] = item
    return patches


def matches(saved, expected):
    return all(key in saved and saved[key] == value for key, value in expected.items())


def deferred_plan(request, initial, baseline, saved, schema, evidence, origin, binding, approval):
    bulk = request["operation"] == "bulk_create"
    base = initial["base_request"]
    intended = {}
    if base and bulk:
        _, intended, _ = plan_bulk_create(base, baseline[1])
    elif base:
        operation, values = request_values(base)
        _, _, values = plan(operation, values, baseline[1])
        intended[values["LookupCode"]] = values
    comparison = compare(intended, baseline, saved, bulk=bulk)
    require(comparison["status"] == "MATCHED", BASELINE_CHANGED,
            "The fresh native state does not match the retained plan. Reconcile the native phase before continuing.")

    if bulk:
        targets = [(row["code"], row["dff"], preview["current_dff"])
                   for row, preview in zip(request["rows"], initial["rows"]) if "dff" in row]
        collections = evidence.get("dff_collections_by_code", {})
    else:
        code = request["code"]
        targets = [(code, request["dff"], initial["current_dff"])]
        collections = {code: evidence.get("dff_collection")}

    approved = approved_patches(approval, binding, {code for code, _, _ in targets}) if approval is not None else {}
    patches, matched = [], []
    require_patch(schema)
    for code, intent, before in targets:
        current, item_path = dff_item(collections.get(code), code, origin)
        body, observed, expected = dff_changes(intent, current, schema, evidence, origin, allow_context_clear=True)
        candidate = {"code": code, "path": item_path, "body": body, "before": observed,
                     "expected": expected} if body else None
        approval_for_code = approved.get(code)
        if approval_for_code:
            if not body and item_path == approval_for_code["path"] and matches(current, approval_for_code["expected"]):
                matched.append(code)
                continue
            require(candidate == approval_for_code, BASELINE_CHANGED,
                    f"Saved DFF evidence or the approved proposal changed for {code}. Reconcile before another write.")
        else:
            require(before is None or matches(current, before), BASELINE_CHANGED,
                    f"Saved DFF values changed for {code} before the approved DFF phase.")
            require(approval is None or not body, BASELINE_CHANGED,
                    f"The current DFF change for {code} is outside the approved proposal.")
        if candidate:
            patches.append(candidate)
        else:
            matched.append(code)
    return {**binding, "status": "DFF_PENDING" if patches else "ALREADY_MATCHES",
            "patches": patches, "matched": matched}


def command(args):
    with project_artifacts(args.project_root) as artifacts:
        request = artifacts.read_json(args.request)
        snapshot = artifacts.read_json(args.baseline)
        evidence = artifacts.read_json(args.evidence)
        require(isinstance(request, dict) and request.get("lookup_type", LOOKUP) == LOOKUP,
                BAD_INPUT, f"Use the delivered lookup type {LOOKUP}.")
        origin = origin_key(args.origin)
        require(not urlsplit(args.origin).path.strip("/") and not urlsplit(args.origin).query,
                BAD_METADATA, "Use the verified Fusion origin without a resource path or query.")
        baseline = read_snapshot(snapshot, args.environment)
        schema = describe_schema(evidence, args.environment, origin)
        operation = request.get("operation")
        context = {"task": TASK, "environment": args.environment, "lookup_type": LOOKUP}
        require(bool(args.saved) == bool(args.saved_evidence) and (not args.approved or args.saved), BAD_INPUT,
                "Supply both fresh native and DFF evidence for continuation and approval recheck.")
        if operation == "update_lookup_type":
            require(not args.saved, BAD_INPUT, "Lookup Type changes end at preview.")
            result = parent_plan(request, baseline[0], snapshot["parent"]["items"][0], schema, origin)
        elif operation == "bulk_create":
            result = bulk_dff_plan(request, baseline[1], child_schema(schema), evidence, origin)
        else:
            result, _, _ = code_plan(request, baseline[1], child_schema(schema), evidence, origin,
                                     saved_dff=evidence.get("dff_collection"))
        if not args.saved:
            status = result.get("status") or ("PLANNED" if result["base_request"] or result["rest_patch"] else "ALREADY_MATCHES")
            return {**context, "status": status, **result}
        require(artifacts.relative_path(args.saved) != artifacts.relative_path(args.baseline)
                and artifacts.relative_path(args.saved_evidence) != artifacts.relative_path(args.evidence), BAD_INPUT,
                "Use separately acquired native and DFF saved-state evidence.")
        saved = read_snapshot(artifacts.read_json(args.saved), args.environment)
        fresh = artifacts.read_json(args.saved_evidence)
        fresh_schema = child_schema(describe_schema(fresh, args.environment, origin))
        approval = artifacts.read_json(args.approved) if args.approved else None
        binding = {**context, "intent_sha256": intent_digest(request, snapshot, evidence, origin)}
        return deferred_plan(request, result, baseline, saved, fresh_schema, fresh, origin, binding, approval)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("project-root", "environment", "origin", "request", "baseline", "evidence"):
        parser.add_argument(f"--{flag}", required=True)
    parser.add_argument("--saved", help="Independent complete native readback for the deferred DFF phase.")
    parser.add_argument("--saved-evidence", help="Fresh deployed metadata and exact saved DFF items.")
    parser.add_argument("--approved", help="Previously approved deferred proposal to recheck or reconcile.")
    try:
        result = command(parser.parse_args())
    except MilestoneError as error:
        result = {"status": "BLOCKED", "code": error.code, "message": str(error)}
    except OSError:
        result = {"status": "BLOCKED", "code": "MILESTONE_ARTIFACT_PATH",
                  "message": "Read the request, baseline and metadata from canonical project paths."}
    except (ValueError, KeyError, AttributeError, TypeError):
        result = {"status": "BLOCKED", "code": BAD_METADATA,
                  "message": "Read the exact project request, baseline and deployed REST metadata before planning."}
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return int(result["status"] == "BLOCKED")


if __name__ == "__main__":
    raise SystemExit(main())
