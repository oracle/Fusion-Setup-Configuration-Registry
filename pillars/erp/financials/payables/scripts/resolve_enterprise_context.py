#!/usr/bin/env python3
"""Shared Payables enterprise selection; adapters call the offline functions.

Only the CLI's optional CRM preflight uses Core's authenticated GET client.
It does not export, import, create prerequisites, or write to Fusion.
"""
from __future__ import annotations

import argparse
import copy
import importlib.util
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlencode, urlsplit

CRM_PATH = "/crmRestApi/resources/11.13.18.05/subscriptionBusinessUnits"
HEADER_ENTITIES = frozenset({"AP_SYSTEM_PARAMETER",
                            "AP_DISTRIBUTION_SET", "AP_REPORTING_ENTITY"})
TASKS = frozenset({"manage-invoice-options", "manage-payment-options",
                  "manage-distribution-sets", "manage-reporting-entities"})


class EnterpriseContextRequired(ValueError):
    """The executor must present this input request before resuming preparation."""

    def __init__(self, operation_id, reason, *, reason_code="missing_enterprise_id"):
        self.request = {
            "status": "NEEDS_INPUT", "operationId": operation_id,
            "field": "EnterpriseId", "reason": reason,
            "reasonCode": reason_code,
            "prompt": "Provide the Enterprise ID for this Business Unit.",
        }
        super().__init__(f"Operation {operation_id}: {reason} {self.request['prompt']}")


def enterprise_id(value):
    """Canonical positive signed-64-bit identifier; never coerce booleans/floats."""
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise ValueError("EnterpriseId must be a positive integer.")
    text = str(value).strip()
    if not re.fullmatch(r"[0-9]+", text) or not 0 < int(text) <= 9223372036854775807:
        raise ValueError("EnterpriseId must be a positive signed-64-bit integer.")
    return str(int(text))


def select_enterprise_id(action, rows, matching_rows, supplied, operation_id):
    """One policy for all tasks: matching update row, singleton export, response."""
    if isinstance(supplied, str) and not supplied.strip():
        supplied = None
    if action != "create":
        if len(matching_rows) != 1 or not str(matching_rows[0].get("EnterpriseId") or "").strip():
            raise ValueError(f"Operation {operation_id}: update requires one matching exported "
                             "row with EnterpriseId; refresh/correct the baseline, not create resolution.")
        chosen = enterprise_id(matching_rows[0]["EnterpriseId"])
        if supplied not in (None, "") and enterprise_id(supplied) != chosen:
            raise ValueError(f"Operation {operation_id}: preserve the exported EnterpriseId on update.")
        return chosen, "matching_export_row"
    distinct = {enterprise_id(row["EnterpriseId"]) for row in rows
                if str(row.get("EnterpriseId") or "").strip()}
    if len(distinct) == 1:
        chosen = next(iter(distinct))
        if supplied not in (None, "") and enterprise_id(supplied) != chosen:
            raise ValueError(f"Operation {operation_id}: supplied EnterpriseId conflicts with the "
                             "single exported EnterpriseId; correct the selected context before continuing.")
        return chosen, "fresh_exact_task_export"
    if supplied not in (None, ""):
        return enterprise_id(supplied), "requester"
    if len(distinct) > 1:
        raise EnterpriseContextRequired(
            operation_id, "The fresh export contains multiple distinct Enterprise IDs; select the intended ID.",
            reason_code="multiple_enterprise_ids")
    raise EnterpriseContextRequired(operation_id, "The fresh export has no nonblank EnterpriseId.")


def resolve_operations(contract, blueprint, baseline):
    """Resolve header context in place without networking; retain child ownership.

    The task adapter has already verified the fresh exact-task ZIP. It retains
    responsibility for selected target/release, reference receipts and approval.
    Explicit action must agree with baseline membership; do not silently turn a
    create into an update or authorize overwriting an existing row.
    """
    if baseline is None:
        return []  # Structural validation only; operational paths require a ZIP.
    entities = {e["name"]: e for e in contract["package"]["entities"]}
    receipts = []
    for index, op in enumerate(blueprint.get("operations", []), 1):
        if not isinstance(op, dict):
            continue
        op.setdefault("id", f"OP-{index:03d}")
        e = entities.get(op.get("entity"), {})
        if e.get("name") not in HEADER_ENTITIES or "EnterpriseId" not in e.get("headers", []):
            continue
        if op.get("action") not in {"create", "update"}:
            continue
        if op["action"] == "update" and "EnterpriseId" not in e["keyFields"]:
            continue  # Non-key update context is preserved directly from the export.
        target, values = op.get("targetKey"), op.get("values")
        if not isinstance(target, dict) or not isinstance(values, dict):
            continue  # The owning adapter reports malformed operation input.
        identity_fields = [f for f in e["keyFields"] if f != "EnterpriseId"]
        if any(f not in target for f in identity_fields):
            continue
        rows = baseline.rows.get(e["name"], [])
        matches = [r for r in rows if all(str(r.get(f, "")) == str(target[f]) for f in identity_fields)]
        supplied = target.get("EnterpriseId") if "EnterpriseId" in e["keyFields"] else values.get("EnterpriseId")
        # A supplied full identity may disambiguate an existing update.
        if op["action"] == "update" and supplied not in (None, "") and "EnterpriseId" in e["keyFields"]:
            matches = [r for r in matches if enterprise_id(r.get("EnterpriseId")) == enterprise_id(supplied)]
        if op["action"] == "create" and matches and "EnterpriseId" not in e["keyFields"]:
            raise ValueError(f"Operation {op['id']}: target already exists in the fresh export; "
                             "select an explicitly intended update instead.")
        chosen, source = select_enterprise_id(op["action"], rows, matches, supplied, op["id"])
        destination = target if "EnterpriseId" in e["keyFields"] else values
        if op["action"] == "create" or "EnterpriseId" in e["keyFields"]:
            destination["EnterpriseId"] = chosen
        receipts.append({"operationId": op["id"], "enterpriseId": chosen,
                         "source": source, "baselineSha256": baseline.archive_sha256})
    return receipts


def crm_enterprise_id(host, bu_name, get_json):
    """Resolve the selected BU, not Enterprise Name; bounded complete pagination.

    get_json is injected by the Core client adapter or tests. Any unavailable,
    malformed, missing or ambiguous result falls back to direct ID intake.
    """
    parsed = urlsplit(host)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("CRM lookup requires the selected credential-free HTTPS target.")
    if parsed.path not in ("", "/") or not isinstance(bu_name, str) or not bu_name.strip():
        raise ValueError("CRM lookup requires an origin and the selected Business Unit name.")
    rows, offset = [], 0
    for _ in range(20):
        query = urlencode({"q": "Name='" + bu_name.replace("'", "''") + "'",
                           "fields": "BusinessUnitId,Name,EnterpriseId,Status",
                           "onlyData": "true", "limit": 100, "offset": offset})
        page = get_json(host.rstrip("/") + CRM_PATH + "?" + query)
        if not isinstance(page, dict) or not isinstance(page.get("items"), list) or type(page.get("hasMore")) is not bool:
            raise ValueError("CRM returned an incomplete business-unit result.")
        items = page["items"]
        if any(not isinstance(item, dict) for item in items):
            raise ValueError("CRM returned malformed business-unit rows.")
        rows.extend(items)
        if not page["hasMore"]:
            break
        if not items:
            raise ValueError("CRM pagination did not advance.")
        offset += len(items)
    else:
        raise ValueError("CRM lookup exceeded its pagination bound.")
    matches = [r for r in rows if r.get("Name") == bu_name and r.get("Status") == "A"]
    if len(matches) != 1:
        raise ValueError("CRM did not return one exact active Business Unit.")
    enterprise_id(matches[0].get("BusinessUnitId"))
    return enterprise_id(matches[0].get("EnterpriseId"))


def _load_adapter(task):
    path = task / "scripts" / "fsm_task_adapter.py"
    spec = importlib.util.spec_from_file_location("payables_enterprise_task_adapter", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", required=True, choices=sorted(TASKS))
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--design", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--properties", type=Path, help="Existing Core auth properties for missing-ID CRM lookup by selected BU.")
    args = parser.parse_args(argv)
    area = Path(__file__).resolve().parents[1]
    adapter = _load_adapter(area / args.task)
    try:
        adapter._validate_new_outputs([args.output], [args.baseline, args.design])
        contract = adapter._load_contract(area / args.task / "e2e-adapter.json")
        baseline = adapter._read_package(args.baseline, contract)
        design = json.loads(args.design.read_text(encoding="utf-8"))
        prepared = prepare_design(contract, design, baseline, args.properties)
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(json.dumps(prepared, indent=2, ensure_ascii=False) + "\n")
        print(json.dumps({"status": "RESOLVED", "output": str(args.output)}))
        return 0
    except EnterpriseContextRequired as exc:
        print(json.dumps(exc.request))
        return 2
    except (ValueError, OSError) as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}))
        return 1


def _validate_design_shape(design):
    """Reject malformed intake before preparing any row or attempting CRM."""
    if not isinstance(design, dict):
        raise ValueError("Design must be a JSON object.")
    operations = design.get("operations")
    if not isinstance(operations, list) or not operations:
        raise ValueError("Design operations must be a nonempty array.")
    context = design.get("enterpriseContext", {})
    if not isinstance(context, dict):
        raise ValueError("enterpriseContext must be a per-operation object.")
    for response in context.values():
        if not isinstance(response, dict):
            raise ValueError("Enterprise response must be an object.")
    operation_ids = set()
    for index, op in enumerate(operations, 1):
        if not isinstance(op, dict):
            raise ValueError(f"Operation {index} must be an object.")
        for field in ("entity", "action"):
            if not isinstance(op.get(field), str) or not op[field].strip():
                raise ValueError(f"Operation {index} {field} must be a nonblank string.")
        if "id" in op and (not isinstance(op["id"], str) or not op["id"].strip()):
            raise ValueError(f"Operation {index} id must be a nonblank string.")
        operation_id = op.get("id", f"OP-{index:03d}")
        if operation_id in operation_ids:
            raise ValueError(f"Operation {index} id must be unique.")
        operation_ids.add(operation_id)
        for field in ("targetKey", "values"):
            if not isinstance(op.get(field), dict):
                raise ValueError(f"Operation {index} {field} must be an object.")


def prepare_design(contract, design, baseline, properties=None, crm_lookup=None):
    """Optional live preflight, invoked only by the routed task preparation step.

    Multiple exported IDs require an explicit ID selection. Only missing-ID
    creates attempt CRM by selected BU; failures request the ID directly.
    enterpriseContext is an intake-only per-operation ID/receipt map.
    """
    _validate_design_shape(design)
    result = copy.deepcopy(design)
    context = result.get("enterpriseContext", {})
    for index, op in enumerate(result.get("operations", []), 1):
        op.setdefault("id", f"OP-{index:03d}")
        response = context.get(op["id"], {})
        if not isinstance(response, dict):
            raise ValueError("Enterprise response must be an object.")
        e = next((e for e in contract["package"]["entities"] if e["name"] == op.get("entity")), {})
        if e.get("name") not in HEADER_ENTITIES or op.get("action") != "create":
            continue
        dest = op["targetKey"] if "EnterpriseId" in e["keyFields"] else op["values"]
        if response.get("enterpriseId") not in (None, ""):
            dest["EnterpriseId"] = enterprise_id(response["enterpriseId"])
        isolated = {"operations": [op]}
        try:
            resolve_operations(contract, isolated, baseline)
            continue
        except EnterpriseContextRequired as exc:
            if exc.request["reasonCode"] == "multiple_enterprise_ids":
                raise  # User must select the intended enterprise; do not call CRM.
        try:
            if crm_lookup is None:
                if properties is None:
                    raise ValueError("CRM authentication is unavailable.")
                root = next(p for p in area_parents() if (p / "core/data-loader/scripts/data_loader_metadata.py").is_file())
                sys.path.insert(0, str(root / "core/data-loader/scripts"))
                import data_loader_metadata as metadata
                config = metadata.read_config(properties)
                selected = result.get("referenceContext", {})
                if (not isinstance(selected, dict)
                        or selected.get("environment") != baseline.metadata.get("ProcessEnv")
                        or urlsplit(selected.get("baseUrl", "")).netloc != urlsplit(config["host"]).netloc
                        or urlsplit(selected.get("baseUrl", "")).scheme != "https"):
                    raise ValueError("CRM target does not match the selected baseline environment/origin.")
                get = lambda url: metadata.get_json(url, config["auth"], stage="resolve Payables enterprise context")
                resolved_id = crm_enterprise_id(config["host"], op["targetKey"]["BuName"], get)
            else:
                resolved_id = crm_lookup(op["targetKey"]["BuName"])
            dest["EnterpriseId"] = enterprise_id(resolved_id)
            response["resolutionSource"] = "CRM selected Business Unit"
            response["baselineSha256"] = baseline.archive_sha256
            response["businessUnitName"] = op["targetKey"]["BuName"]
            context[op["id"]] = response
            result["enterpriseContext"] = context
        except Exception:
            # Do not leak auth, HTTP payloads or customer data in a fallback.
            raise EnterpriseContextRequired(op["id"], "CRM could not resolve the selected Business Unit's EnterpriseId.", reason_code="crm_unresolved") from None
    resolve_operations(contract, result, baseline)
    return result


def area_parents():
    return Path(__file__).resolve().parents


if __name__ == "__main__":
    raise SystemExit(main())
