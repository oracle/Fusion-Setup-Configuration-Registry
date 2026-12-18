"""Normalize approved current template readbacks; offline, never calls Fusion."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit

NAME = "Potential Rating Questionnaire Template"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def origin(value):
    parsed = urlsplit(value)
    require(parsed.scheme == "https" and parsed.hostname and not parsed.username
            and not parsed.password and not parsed.query and not parsed.fragment,
            "A credential-free HTTPS target is required.")
    require(parsed.port in (None, 443), "Only the configured HTTPS origin is supported.")
    return f"https://{parsed.hostname.lower()}"


def complete(payload):
    require(isinstance(payload, dict), "Expected a collection response.")
    rows = payload.get("items")
    require(isinstance(rows, list) and all(isinstance(row, dict) for row in rows),
            "Expected object items.")
    require(payload.get("hasMore") is False and payload.get("offset") == 0
            and payload.get("count") == len(rows), "Incomplete collection evidence.")
    if "totalResults" in payload:
        require(payload["totalResults"] == len(rows), "Incomplete collection totals.")
    return rows


def one(rows, predicate, message):
    matches = [row for row in rows if predicate(row)]
    require(len(matches) == 1, message)
    return matches[0]


def normalize(selector, templates, subscribers, *, target, checked_at):
    """Caller owns authenticated collection, freshness and immutable source refs."""
    parsed_target = urlsplit(target)
    require(parsed_target.path in ("", "/"), "Target must be an origin.")
    target = origin(target)
    timestamp = datetime.fromisoformat(checked_at.replace("Z", "+00:00"))
    require(timestamp.tzinfo is not None, "Evidence timestamp must include a timezone.")
    subscriber = one(complete(subscribers), lambda r: r.get("SubscriberCode") == "TR",
                     "Talent Review subscriber must resolve exactly once.")
    subscriber_name = subscriber.get("SubscriberName")
    require(isinstance(subscriber_name, str) and bool(subscriber_name.strip()),
            "Canonical subscriber name is missing.")
    selected = one(complete(selector), lambda r: r.get("QstnrTemplateName") == NAME,
                   "Template selector must resolve exactly once.")
    code = selected.get("QstnrTemplateCode")
    require(isinstance(code, str) and bool(code.strip()), "Portable template code is missing.")
    template = one(complete(templates), lambda r: r.get("Name") == NAME,
                   "V2 template name must resolve exactly once.")
    require(template.get("SubscriberCode") == "TR"
            and template.get("SubscriberName") == subscriber_name,
            "V2 template subscriber differs from resolved Talent Review identity.")
    require(template.get("QuestionnaireCode") == code,
            "V2 portable code differs from template selector.")
    require(template.get("Status") == "A" and template.get("SeededRow") == "Y",
            "The exact active seeded template is required.")
    for key in ("QstnrTemplateId", "QuestionnaireId"):
        if selected.get(key) is not None:
            require(str(selected[key]) == str(template.get(key)), "Template identity join differs.")
    links = templates.get("links", [])
    require(isinstance(links, list), "Missing V2 collection self link.")
    self_links = [link.get("href") for link in links if isinstance(link, dict)
                  and link.get("rel") == "self"]
    require(len(self_links) == 1 and isinstance(self_links[0], str),
            "Exactly one V2 collection self link is required.")
    self_url = urlsplit(self_links[0])
    require(origin(self_links[0]) == target
            and self_url.path.rstrip("/").endswith("/questionnaireTemplatesV2"),
            "V2 evidence source differs from target or resource.")
    # IDs and opaque runtime URLs are used only for identity checks, never emitted.
    return {
        "status": "resolved", "source_kind": "target_readback",
        "source_resource": "questionnaireTemplatesV2", "target": target,
        "checked_at": checked_at, "match_count": 1,
        "source_fingerprints": {
            key: hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
            for key, value in (("selector", selector), ("templates_v2", templates), ("subscribers", subscribers))
        },
        "template_reference_evidence": {
            "TemplateQstnrCode": code, "TemplateName": NAME,
            "SubscriberCode": "TR", "SubscriberName": subscriber_name,
            "Status": "A", "SeededRow": "Y",
        },
        "template_capability_observations": {
            key: template[key] for key in ("RadioButtonListFlag", "TemplateFormats")
            if key in template
        },
        "boundary": "CALLER_ATTESTED_IDENTITY_CONTEXT_NOT_HDL_OR_IMPORT_APPROVAL",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("selector", "templates", "subscribers"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument("--checked-at", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        read = lambda p: json.loads(p.read_text(encoding="utf-8-sig"))
        result = normalize(read(args.selector), read(args.templates), read(args.subscribers),
                           target=args.target, checked_at=args.checked_at)
        if not args.dry_run:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8") as handle:
                json.dump(result, handle, indent=2)
                handle.write("\n")
        print(json.dumps(result, indent=2))
        return 0
    except (ValueError, OSError, TypeError, KeyError):
        print(json.dumps({"status": "blocked", "failure_class": "input_validation",
                          "message": "Template evidence is incomplete, inconsistent, or cannot be persisted; inspect the scoped resolver contract."}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
