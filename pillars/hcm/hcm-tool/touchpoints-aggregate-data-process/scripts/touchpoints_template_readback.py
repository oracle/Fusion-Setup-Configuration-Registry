"""Read Touchpoints template state through target-returned V2 links; GET only."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit, urlunsplit

from runpy import run_path

load_repo_module = run_path(str(
    Path(__file__).resolve().parent / "repository_module.py"
))["load_repo_module"]

ROOT = Path(__file__).resolve().parents[5]
FIELDS = ("Name,SubscriberName,Status,ScoredFlag,QstnrTemplateId,SectionOrder,"
          "SectionPresentation,SeededRow,InUse,CalculationRule,AllowSectionChange,"
          "AllowFormatChange,AllowIntroChange,TemplateFormats,PrivacyFlag")


def links(record):
    return record.get("@context", {}).get("links", record.get("links", []))


def link(record, relation, name=None):
    matches = [x.get("href") for x in links(record)
               if x.get("rel") == relation and (name is None or x.get("name") == name)]
    if len(matches) != 1 or not isinstance(matches[0], str):
        raise ValueError("Missing or ambiguous returned " + relation + " link")
    return matches[0]


def collection_locator(context):
    """A target capture supplies routing context, never validation evidence."""
    return link(context, "self")


def pages(get, url, parameters):
    offset, fingerprints = 0, set()
    while True:
        page = get(url, {**parameters, "limit": "500", "offset": str(offset)})
        items = page.get("items")
        if not isinstance(items, list) or type(page.get("hasMore")) is not bool:
            raise ValueError("Incomplete collection response")
        if "offset" in page and page["offset"] != offset:
            raise ValueError("Non-progressing pagination")
        if any(not isinstance(x, dict) for x in items):
            raise ValueError("Invalid collection item")
        fingerprint = json.dumps(items, sort_keys=True)
        if fingerprint in fingerprints or page["hasMore"] and not items:
            raise ValueError("Non-progressing pagination")
        fingerprints.add(fingerprint)
        yield from items
        if not page["hasMore"]:
            break
        offset += len(items)


def read_template(get, collection_url, name, code):
    """The existing LOV proves the portable code; V2 proves state and hierarchy."""
    locator = urlsplit(collection_url)
    if not locator.path.endswith("/questionnaireTemplatesV2") or locator.fragment:
        raise ValueError("Expected a target-returned questionnaireTemplatesV2 collection")
    # Do not inherit filters, locale guesses, or a captured tenant's credentials.
    collection_url = urlunsplit(locator._replace(query=""))
    if not name or not code or any(c in code for c in "'\r\n"):
        raise ValueError("An exact template name and portable code are required")
    lov = list(pages(get, "/hcmRestApi/resources/11.13.18.05/questionnaireTemplatesLOV", {
        "q": "QstnrTemplateCode='" + code + "'",
        "fields": "QstnrTemplateCode,QstnrTemplateName", "onlyData": "true"}))
    if len(lov) != 1 or str(lov[0].get("QstnrTemplateCode")) != code or lov[0].get("QstnrTemplateName") != name:
        raise ValueError("Portable template code/name did not resolve uniquely")
    candidates = list(pages(get, collection_url, {
        "finder": "findByWord;SubscriberCode=HRE", "fields": FIELDS, "onlyData": "false"}))
    matches = [x for x in candidates if x.get("Name") == name and x.get("SubscriberName") == "Touchpoints"]
    if len(matches) != 1:
        raise ValueError("V2 template readback missing or ambiguous; do not infer missing setup")
    item = matches[0]
    item_url = link(item, "canonical")
    item_path = urlsplit(item_url).path
    if not item_path.startswith(locator.path + "/") or "/" in item_path[len(locator.path) + 1:]:
        raise ValueError("Returned template link is outside the selected collection")
    detail = get(item_url, {})
    for field in ("Name", "SubscriberName", "QstnrTemplateId"):
        if field not in item or detail.get(field) != item[field]:
            raise ValueError("Returned template identity differs from selected item")
    for field in ("ScoredFlag", "PrivacyFlag"):
        if type(detail.get(field)) is not bool:
            raise ValueError("V2 " + field + " must be a JSON boolean")
    for field in ("Status", "CalculationRule"):
        if not isinstance(detail.get(field), str) or not detail[field]:
            raise ValueError("Missing V2 " + field)
    sections_url = link(detail, "child", "sections")
    if urlsplit(sections_url).path != item_path + "/child/sections":
        raise ValueError("Section link does not belong to the selected template")
    sections = list(pages(get, sections_url, {"onlyData": "false"}))
    # Keep target IDs and links transient; preserve nulls and actual value types.
    settings = {k: detail[k] for k in FIELDS.split(",") if k in detail and k != "QstnrTemplateId"}
    portable_sections = [{k: v for k, v in x.items()
                          if k not in ("@context", "links", "CreatedBy", "LastUpdatedBy")
                          and not k.endswith("Id") and not isinstance(v, (dict, list))}
                         for x in sections]
    source_hash = hashlib.sha256(json.dumps([detail, sections], sort_keys=True).encode()).hexdigest()
    return {"resource": "questionnaireTemplatesV2", "template_code": code,
            "settings": settings, "sections": portable_sections,
            "readback_complete": True, "source_fingerprint": source_hash}


class CoreGet:
    def __init__(self, properties):
        sys.path.insert(0, str(ROOT / "core/fusion-api/rest-api-client/scripts"))
        core = load_repo_module("core/fusion-api/rest-api-client/scripts/rest_client_common.py")
        auth = load_repo_module("core/auth/fusion-oauth-authentication/scripts/fusion_auth.py")
        self.core, self.auth = core, auth
        self.props = auth.oauth_service_properties(core.read_properties(properties), "standard")
        token = auth.load_cached_access_token(self.props, auth.token_cache_path(self.props, "auto"))
        if not token:
            raise PermissionError("Authentication handoff required through core auth and Chrome")
        self.token = auth.BoundAccessToken(token, auth.request_context(self.props))

    def __call__(self, url, parameters):
        # Shared transport enforces the configured HTTPS origin for every link.
        target = self.core.build_url(self.props, url, parameters)
        raw, _, status = self.core.request_bytes(
            self.props, target, method="GET", access_token=self.token,
            headers={"REST-Framework-Version": "9"}, json_body=None, timeout=60)
        if not 200 <= status < 300:
            raise ValueError("V2 readback request failed; HTTP " + str(status))
        result = json.loads(raw)
        if not isinstance(result, dict):
            raise ValueError("Invalid V2 readback response")
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--context-response", required=True, type=Path,
                        help="Current target capture containing the V2 collection self link")
    parser.add_argument("--name", required=True)
    parser.add_argument("--code", required=True)
    parser.add_argument("--properties", type=Path, default=ROOT / "core/auth/fusionEnv.properties")
    parser.add_argument("--dry-run", action="store_true", help="Validate the supplied locator offline; no authentication or GET")
    args = parser.parse_args()
    try:
        locator = collection_locator(json.loads(args.context_response.read_text()))
        if args.dry_run:
            if not urlsplit(locator).path.endswith("/questionnaireTemplatesV2"):
                raise ValueError("Invalid V2 collection locator")
            print(json.dumps({"status": "plan_only", "external_calls": False}))
            return 0
        client = CoreGet(args.properties)
        # Reject a cross-environment capture before even making the LOV call.
        client.auth.rest_url(client.props, locator)
        result = read_template(client, locator, args.name, args.code)
        result.update(status="readback_received", environment=client.props["environment"])
        print(json.dumps(result, indent=2))
        return 0
    except Exception as error:
        # Source data, tokens, response bodies and URLs must not leak in diagnostics.
        failure = "auth/authz" if isinstance(error, PermissionError) else "catalog mismatch" if isinstance(error, ValueError) else "transport/environment"
        print(json.dumps({"status": "blocked", "failure_class": failure,
                          "message": str(error) if isinstance(error, (ValueError, PermissionError)) else "V2 readback failed; inspect the declared client/authentication diagnostic",
                          "external_writes": False}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
