"""Read-only activation impact resolution. No write or approval shortcuts."""
import json
from resolve_questionnaire_compatibility import CONTRACT, check_provenance, require

FIELDS = "FeedbackReqTmplId,Name,StatusCode,TemplateType"
POLICY = "https://docs.oracle.com/en/cloud/saas/readiness/hcm/26a/tama-26a/26A-talent-mgmt-wn-f41981.htm"


def active_goal_templates(client):
    """Read the declared collection completely; filter locally, never infer uniqueness."""
    path = json.loads(CONTRACT.read_text())["operations"]["list_templates"]["path"]
    active, seen, offset = [], set(), 0
    for _ in range(1000):
        data = client.request("GET", path, {"fields": FIELDS, "onlyData": "true",
                                           "limit": "100", "offset": str(offset)})
        rows = data.get("items")
        require(isinstance(rows, list) and type(data.get("hasMore")) is bool,
                "ACTIVATION_IMPACT_INCOMPLETE", "Activation inventory is incomplete.")
        for row in rows:
            require(isinstance(row, dict) and all(row.get(k) is not None for k in FIELDS.split(",")),
                    "ACTIVATION_IMPACT_INCOMPLETE", "Activation inventory is missing required fields.")
            key = str(row["FeedbackReqTmplId"])
            require(key not in seen, "ACTIVATION_IMPACT_INCOMPLETE", "Repeated inventory identity; restart review.")
            seen.add(key)
            require(row["StatusCode"] in ("A", "I"), "ACTIVATION_IMPACT_INCOMPLETE", "Unknown template status.")
            if row["TemplateType"] == "ORA_PERF_GOAL" and row["StatusCode"] == "A":
                active.append({k: str(row[k]) for k in FIELDS.split(",")})
        if not data["hasMore"]:
            return sorted(active, key=lambda r: r["FeedbackReqTmplId"])
        require(bool(rows), "ACTIVATION_IMPACT_INCOMPLETE", "Empty nonterminal inventory page.")
        offset += len(rows)
    require(False, "ACTIVATION_IMPACT_INCOMPLETE", "Inventory page limit exceeded.")


def activation_impact(spec, client=None, now=None):
    evidence = spec.get("preflight", {}).get("goal_activation_impact")
    require(isinstance(evidence, dict), "ACTIVATION_IMPACT_UNKNOWN", "Resolve the complete current goal-template inventory.")
    check_provenance(evidence, spec["context"], now)
    target = str(spec.get("preflight", {}).get("current_template", {}).get("FeedbackReqTmplId", ""))
    require(target and evidence.get("target_id") == target and evidence.get("policy_source") == POLICY
            and evidence.get("complete") is True and isinstance(evidence.get("active_templates"), list),
            "ACTIVATION_IMPACT_UNKNOWN", "Impact must bind the target, complete inventory and activation policy.")
    rows = evidence["active_templates"]
    require(all(isinstance(r, dict) and all(isinstance(r.get(k), str) and r[k] for k in FIELDS.split(","))
                and r["TemplateType"] == "ORA_PERF_GOAL" and r["StatusCode"] == "A" for r in rows)
            and len({r["FeedbackReqTmplId"] for r in rows}) == len(rows),
            "ACTIVATION_IMPACT_UNKNOWN", "Invalid active-template inventory.")
    rows = sorted(rows, key=lambda r: r["FeedbackReqTmplId"])
    if client is not None:
        require(active_goal_templates(client) == rows, "ACTIVATION_IMPACT_CHANGED",
                "Active goal templates changed; refresh impact and approval.")
    return {"target_id": target, "active_templates": rows,
            "templates_to_be_inactivated": [r for r in rows if r["FeedbackReqTmplId"] != target],
            "effect": "Activating this performance-goal template makes other performance-goal templates inactive.",
            "policy_source": POLICY}
