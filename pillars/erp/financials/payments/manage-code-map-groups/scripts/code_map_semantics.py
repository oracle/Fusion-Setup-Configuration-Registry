"""Source-backed Code Map Group semantics; offline only.

SRC-IMPL-003/059/061 and SRC-DEEP-CSV/TL/TLMAP/LANG establish the
hierarchy, parent aliases, required values and language propagation below.
No environment, language list, approval or reference value is defaulted.
"""
from copy import deepcopy

ROOT = "IBY_CODE_MAP_GROUP"
FIELD = "ORA_IBY_CODE_MAP_FIELD"
TL = "IBY_CODE_MAP_GROUP_TRANSLATION"
VALUE = "ORA_IBY_CODE_MAP_FIELD_VALUE"
GROUP_ALIAS = ROOT + ".CodeMapGroupCode"
NAME_ALIAS = ROOT + ".CodeMapGroupName"
FIELD_ALIAS = FIELD + ".CodeMapFieldName"
TRANSLATED = ("CodeMapGroupName", "Description")
REQUIRED = {ROOT: ("CodeMapGroupName",), FIELD: ("ReturnInputFlag",),
            TL: ("CodeMapGroupName", "SourceLang"), VALUE: ("OutputValue",)}


def group(entity, row):
    return row[GROUP_ALIAS] if entity == VALUE else row["CodeMapGroupCode"]


def plan(api, contract, baseline, blueprint):
    """Derive exact candidate context and expected export from reviewed intent.

    Ancestor/context and propagated TL rows are deterministic, visible in the
    preview and hash-bound blueprint. They are not new user-requested operations.
    Every command recomputes them; supplied candidate rows get no exemption.
    """
    fail = api.AdapterError
    entities = api._entity_map(contract)
    before = {n: api._row_index(baseline, e) for n, e in entities.items()}
    after = deepcopy(before)
    selected = {n: set() for n in entities}
    explicit = {}
    touched = set()
    for op in blueprint["operations"]:
        n = op["entity"]
        e = entities[n]
        key = api._target_tuple(e, op["targetKey"])
        row = dict(before[n].get(key, {h: "" for h in e["headers"]}))
        row.update(op["targetKey"])
        row.update(op["values"])
        if op["action"] == "create" and n == ROOT and row["CodeMapGroupCode"].upper().startswith("ORA_"):
            raise fail("CMG_RESERVED_CODE: new implementor group codes cannot use ORA_.")
        if n == FIELD and op["action"] == "update" and set(op["values"]) & {"InputValueSet", "OutputValueSet"}:
            raise fail("CMG_INSERT_ONLY: lookup types cannot be updated on an existing field.")
        explicit[n, key] = op
        after[n][key] = row
        selected[n].add(key)
        touched.add(group(n, row))
    scope = blueprint.get("resolvedScope", {})
    context = scope.get("codeMapContext", {}) if isinstance(scope, dict) else {}
    if not isinstance(context, dict):
        raise fail("CMG_LANGUAGE_CONTEXT: codeMapContext must be an object.")
    session = context.get("sessionLanguage")
    languages = context.get("installedLanguages")
    evidence = context.get("evidence", {})
    if (not isinstance(session, str) or not session or not isinstance(languages, list)
            or not languages or any(not isinstance(x, str) or not x or len(x) > 4 for x in languages)
            or len(set(languages)) != len(languages) or session not in languages
            or not isinstance(evidence, dict)
            or any(not isinstance(evidence.get(k), str) or not evidence[k].strip()
                   for k in ("sessionLanguage", "installedLanguages"))
            or context.get("baselineSha256") != baseline.archive_sha256):
        raise fail("CMG_LANGUAGE_CONTEXT: bind verified sessionLanguage, complete installedLanguages, evidence receipts and baselineSha256 in resolvedScope.codeMapContext.")
    for code in sorted(touched):
        root = after[ROOT].get((code,))
        if root is None:
            raise fail(f"CMG_PARENT_MISSING: group {code!r} has no baseline or requested root.")
        selected[ROOT].add((code,))
        original = before[ROOT].get((code,))
        existing_tl = {k[1]: r for k, r in before[TL].items() if k[0] == code}
        if original:
            if set(existing_tl) != set(languages):
                raise fail(f"CMG_TL_COVERAGE: group {code!r} needs a complete installed-language baseline.")
            if any(original[f] != existing_tl[session][f] for f in TRANSLATED):
                raise fail("CMG_SESSION_ALIGNMENT: baseline root values differ from the verified session-language translation; refresh in the import session language.")
        changes = {f: root[f] for f in TRANSLATED if original is None or root[f] != original[f]}
        for language in languages:
            key = (code, language)
            prior = before[TL].get(key)
            if prior is None:
                row = {h: "" for h in entities[TL]["headers"]}
                row.update(CodeMapGroupCode=code, Language=language, SourceLang=session,
                           **{f: root[f] for f in TRANSLATED})
                after[TL][key] = row
                selected[TL].add(key)
            elif changes and (language == session or prior["SourceLang"] == session):
                after[TL][key] = dict(prior, **changes, SourceLang=session)
                selected[TL].add(key)
            # Explicit translation intent follows base propagation. Independent
            # translations remain unchanged unless expressly requested.
            if (TL, key) in explicit:
                after[TL][key].update(explicit[TL, key]["values"])
                selected[TL].add(key)
        if any(after[TL][code, session][f] != root[f] for f in TRANSLATED):
            raise fail("CMG_TRANSLATION_CONFLICT: root and session-language translation must express the same final name and description.")
    # Values require their owning field, even if neither ancestor was edited.
    for key in list(selected[VALUE]):
        row = after[VALUE][key]
        parent = (group(VALUE, row), row[FIELD_ALIAS])
        if parent not in after[FIELD]:
            raise fail(f"CMG_PARENT_MISSING: mapping value has no owning field {parent!r}.")
        selected[FIELD].add(parent)
    # Refresh exported ancestor aliases for all retained descendants. Only
    # selected package rows are emitted; omitted child business data is kept.
    for n in (FIELD, TL, VALUE):
        for key, row in after[n].items():
            code = group(n, row)
            if code not in touched:
                continue
            parent = after[ROOT][code,]
            expected = {GROUP_ALIAS: code, NAME_ALIAS: parent["CodeMapGroupName"]}
            if n == VALUE:
                expected[FIELD_ALIAS] = key[1]
                expected[FIELD + ".CodeMapGroupCode"] = code
            op = explicit.get((n, key))
            for field, value in expected.items():
                if field not in row:
                    continue
                if op and field in {**op["targetKey"], **op["values"]} and row[field] != value:
                    raise fail(f"CMG_PARENT_ALIAS: {n}.{field} contradicts its owning parent.")
                # Non-requested baseline aliases may change only as a known
                # consequence of a root rename, never to reparent a row.
                if field in (GROUP_ALIAS, FIELD + ".CodeMapGroupCode") and row[field] not in ("", value):
                    raise fail(f"CMG_PARENT_ALIAS: {n} contains inconsistent baseline parent context.")
                row[field] = value
    # Public preflight is the only confirmed reference-resolution contract.
    # Receipts are caller-supplied evidence, not independently authenticated by
    # this offline runtime. Exact scope/value/baseline binding is mandatory;
    # unavailable or zero/ambiguous matches cannot be treated as success.
    receipts = context.get("referenceReceipts", [])
    if not isinstance(receipts, list):
        raise fail("CMG_REFERENCE_RECEIPT: referenceReceipts must be an array.")
    def require_reference(kind, lookup_type, code=""):
        matches = [r for r in receipts if isinstance(r, dict)
                   and r.get("kind") == kind and r.get("lookupType") == lookup_type
                   and r.get("code", "") == code and r.get("viewApplicationId") == 0
                   and r.get("baselineSha256") == baseline.archive_sha256
                   and r.get("status") == "matched" and r.get("matchCount") == 1
                   and isinstance(r.get("evidence"), str) and r["evidence"].strip()]
        if len(matches) != 1:
            raise fail(f"CMG_REFERENCE_RECEIPT: require exactly one successful scoped {kind} preflight receipt for {lookup_type!r}/{code!r} (ViewApplicationId=0).")
    for (n, key), op in explicit.items():
        row = after[n][key]
        if n == FIELD:
            for field in ("InputValueSet", "OutputValueSet"):
                if field in op["values"] and row[field]:
                    require_reference("lookup-type", row[field])
        elif n == VALUE:
            parent = after[FIELD][group(n, row), row[FIELD_ALIAS]]
            if op["action"] == "create" and parent["InputValueSet"]:
                require_reference("lookup-code", parent["InputValueSet"], row["InputValue"])
            if "OutputValue" in op["values"] and parent["OutputValueSet"]:
                require_reference("lookup-code", parent["OutputValueSet"], row["OutputValue"])
    for n in entities:
        for key in selected[n]:
            row = after[n][key]
            for field in REQUIRED[n]:
                if not row.get(field):
                    raise fail(f"CMG_REQUIRED_VALUE: {n}.{field} must not be blank.")
            if n == TL and (row["Language"] not in languages or row["SourceLang"] not in languages):
                raise fail("CMG_LANGUAGE_DOMAIN: Language and SourceLang must be installed codes.")
            if n == FIELD and row["ReturnInputFlag"] not in ("Y", "N"):
                raise fail("CMG_RETURN_INPUT_FLAG: use Y or N.")
            for field in entities[n]["headers"]:
                if field not in entities[n]["auditFields"]:
                    api._validate_field_value(entities[n], field, row[field], "CMG_EFFECTIVE_ROW")
    names = {}
    for key, row in after[ROOT].items():
        name = row["CodeMapGroupName"]
        if name and name in names and (key in selected[ROOT] or names[name] in selected[ROOT]):
            raise fail("CMG_DUPLICATE_NAME: group name must be unique in the baseline and requested plan.")
        names[name] = key
    rows = {n: [] for n in entities}
    effects = []
    for n, e in entities.items():
        for key in sorted(selected[n]):
            row = dict(after[n][key])
            for audit in e["auditFields"]:
                row[audit] = ""
            rows[n].append(row)
            effects.append({"entity": n, "targetKey": dict(zip(e["keyFields"], key)),
                            "role": "requested" if (n, key) in explicit else "derived-context-or-translation",
                            "values": {f: row[f] for f in e["headers"] if f not in e["auditFields"]}})
    return rows, after, effects


def candidate_issues(api, contract, candidate, baseline, blueprint):
    expected, _, effects = plan(api, contract, baseline, blueprint)
    issues = []
    if blueprint.get("codeMapEffects") != effects:
        issues.append({"code": "CMG_EFFECT_BINDING", "message": "Blueprint lacks the exact reviewed hierarchy/translation effects; normalize again."})
    for e in contract["package"]["entities"]:
        actual = api._row_index(candidate, e)
        wanted = {api._row_key(e, row): row for row in expected[e["name"]]}
        if actual != wanted:
            issues.append({"code": "CMG_EXACT_CANDIDATE", "message": f"{e['name']} rows differ from the exact requested and derived plan (including aliases/audit blanks)."})
    return issues


def reconcile(api, contract, baseline, candidate, persisted, blueprint, requirements):
    issues = candidate_issues(api, contract, candidate, baseline, blueprint)
    if candidate.member_bytes[contract["package"]["metadataMember"]] != baseline.member_bytes[contract["package"]["metadataMember"]]:
        issues.append({"code": "CMG_METADATA", "message": "Candidate metadata differs from baseline."})
    for package in (baseline, candidate, persisted):
        if api._schema_fingerprint(contract, package) != contract["package"]["schemaFingerprint"]:
            issues.append({"code": "CMG_SCHEMA", "message": "Package schema differs from task contract."})
        if any(package.metadata[k] != baseline.metadata[k] for k in ("ProcessEnv", "ProcessRelease")):
            issues.append({"code": "CMG_PROVENANCE", "message": "Reconciliation packages differ in environment or release."})
    _, expected, _ = plan(api, contract, baseline, blueprint)
    differences = []
    for e in contract["package"]["entities"]:
        actual = api._row_index(persisted, e)
        for key, row in expected[e["name"]].items():
            if key not in actual:
                differences.append(f"{e['name']}:{key}:missing")
                continue
            for field in e["headers"]:
                if field not in e["auditFields"] and row[field] != actual[key][field]:
                    differences.append(f"{e['name']}:{key}:{field}")
    matrix = [{"requirementId": r["id"], "requirement": r["requirement"],
               "requested": r.get("requestedValue", "exact source-backed plan"),
               "candidate": "exact" if not issues else issues,
               "persisted": "exact" if not differences else differences,
               "passed": not issues and not differences,
               "detail": "Compared every baseline/requested/propagated row and non-audit field; unrelated concurrent creates allowed."} for r in requirements]
    return {"schemaVersion": api.SCHEMA_VERSION, "status": "PASS" if not issues and not differences else "FAIL",
            "task": contract["task"], "baselineSha256": baseline.archive_sha256,
            "candidateSha256": candidate.archive_sha256, "exportSha256": persisted.archive_sha256,
            "requirementMatrix": matrix, "mismatchCount": sum(not r["passed"] for r in matrix),
            "errors": issues, "semanticDifferences": differences}


def rollback_design(api, contract, before, current, forward):
    if any(op["action"] != "update" for op in forward["operations"]):
        raise api.AdapterError("Automatic rollback currently supports update operations only.")
    _, expected, effects = plan(api, contract, before, forward)
    if forward.get("codeMapEffects") != effects:
        raise api.AdapterError("CMG_EFFECT_BINDING: forward blueprint effects are not bound.")
    operations = []
    for e in contract["package"]["entities"]:
        n = e["name"]
        old = api._row_index(before, e)
        now = api._row_index(current, e)
        for key, desired in expected[n].items():
            prior = old.get(key)
            if prior is None:
                raise api.AdapterError("CMG_ROLLBACK_CREATE: reverse update cannot remove created translation or child rows.")
            changed = {f: prior[f] for f in e["headers"]
                       if f not in e["auditFields"] and prior[f] != desired[f]}
            if not changed:
                continue
            if key not in now or any(now[key][f] != desired[f] for f in changed):
                raise api.AdapterError("CMG_ROLLBACK_DRIFT: current state differs from the forward effect; reconcile concurrent changes before reversal.")
            # Export-only aliases reverse with their owning root. Never turn
            # them into unsupported child business-field updates.
            values = {f: v for f, v in changed.items() if f in e["updateFields"]}
            if values:
                operations.append({"id": f"RB-OP-{len(operations)+1:03d}", "action": "update",
                                   "entity": n, "targetKey": dict(zip(e["keyFields"], key)),
                                   "values": values, "preserveOtherValues": True,
                                   "preserveUnspecifiedRows": True})
    if not operations:
        raise api.AdapterError("CMG_ROLLBACK_NO_CHANGE: forward design has no changed fields to reverse.")
    scope = deepcopy(forward["resolvedScope"])
    scope["codeMapContext"]["baselineSha256"] = current.archive_sha256
    return {"operations": operations, "resolvedScope": scope,
            "prerequisites": forward.get("prerequisites", []), "warnings": []}
