# Environment and release qualification

Use this handoff when moving the issuer/address create route to a new environment or release. No environment name, principal, release, sample issuer or previous waiver is a default. Payment assignments and bank accounts have separate contracts. The current route creates a new issuer; it does not silently update an existing party, add a site to one, or recover a partial import.

## Per-run configuration

Store the target configuration and all evidence in the active private project. Supply exactly these four strings to `issuer_qa_handoff.py compatibility --target`:

```json
{
  "environment": "<selected-environment>",
  "baseUrl": "https://<selected-fusion-host>",
  "exportEnvironment": "<exact-ProcessEnv-from-verified-target>",
  "release": "<actual-target-ProcessRelease>"
}
```

`exportEnvironment` is the export's identity, which can differ from the friendly environment alias. Independently confirm the mapping through the active core workflow; copying values from an arbitrary ZIP does not verify target identity. Keep OAuth configuration in the approved authentication location, never in this file or the project. Do not reuse an old account/privilege attestation after switching the principal.

Export a fresh template and current-data baseline through the routed export skills. Retain ZIPs under `project/{project_id}/exports/`. Execute locally:

```text
python scripts/issuer_qa_handoff.py compatibility --template <template.zip> --baseline <baseline.zip> --target <target.json> --report <compatibility.json>
```

The check binds both hashes, exact target export identity/release and the adapter's member/path/header/type fingerprint. The authoring evidence release is provenance, not a version pin. A matching schema permits generation; it does not prove unchanged importer behavior. A mismatch stops generation until source review and adapter regeneration. Re-run after a patch, release upgrade or export replacement. There is no claim of support for every future release.

## Scoped reference capture through core

After input normalization and Task Hook selection of the declared core lookup step:

```text
python scripts/issuer_qa_handoff.py read-plan --blueprint <blueprint.json> --environment <env> --base-url <https-origin> --report <read-plan.json>
```

The script performs no network calls. Pass each generated request to `core/fusion-api/rest-api-client/scripts/fusion_rest_client.py` through the selected core workflow, with its verified target properties and standard Fusion scope. It selects GET only for exact requested PartyNumber and TerritoryCode. Use structured arguments (endpoint, `--method GET`, repeated `--query key=value`, `--output <new-project-artifact>`), never shell interpolation of input values. Core owns authentication, transport and diagnostics. Check privileges and target identity first. Each successful page is private evidence; never print customer payloads to a shared log.

Start at offset 0. While `hasMore=true`, request the same endpoint and filter with offset advanced by returned count. Do not follow server links to a different target, skip pages, or reinterpret 401/403/404/transport failures as empty results. Empty nonterminal pages stop collection. For identifiers outside letters, numbers, underscore, period, colon and hyphen, the current planner blocks rather than guessing filter-expression escaping; source-qualify that contract before extending it.

Persist captures as `{ "planSha256": "<plan hash>", "pages": [...] }`. Each page contains `request` (the exact plan request, including category, key, method, endpoint and query, with the actual offset), `environment`, `baseUrl`, `httpStatus`, `capturedAt` (timezone timestamp from collection), `sourceRef` (core audit record) and `response` (the raw JSON collection). Do not fabricate a successful status or a collection timestamp during normalization.

```text
python scripts/issuer_qa_handoff.py normalize-captures --blueprint <blueprint.json> --environment <env> --base-url <https-origin> --captures <captures.json> --report <partial-reference-evidence.json>
```

Normalization validates request/target bindings, complete pagination, exact scope, HTTP success and freshness. It deliberately returns INCOMPLETE with exit code 2: complete reads do not establish unrestricted visibility or country-specific required fields. Review authenticated core provenance before merging with qualified evidence under [issuer-evidence-contract.md](issuer-evidence-contract.md). JSON hashes are integrity bindings, not proof of source authenticity. Missing visibility remains false, and missing requiredness is not converted to an empty list.

Supported source contracts: Oracle's current rolling [Hub Organizations GET](https://docs.oracle.com/en/cloud/saas/sales/faaps/op-huborganizations-get.html) and [Territories GET](https://docs.oracle.com/en/cloud/saas/sales/faaps/op-fndterritories-get.html), reviewed 2026-10-29. The REST resource version `11.13.18.05` is distinct from the Fusion quarterly release. The territory resource exposes enabled/obsolete flags; its address-style/validation labels alone do not specify a complete required-field or geography validator. These rolling docs are not proof of a particular tenant build.

## Outstanding evidence before live QA

| Check | Required evidence / owner |
| --- | --- |
| Party absence | Complete scoped organization read plus independently confirmed visibility; Fusion security owner |
| Global site ownership | Qualified read that covers any owner, not just requested/new organizations; Expenses/CDM API owner |
| Country requiredness/geography | Exact target rules and a supported validation receipt for each supplied address; Fusion setup/CDM owner |
| Field limits | FSM import-field limits with exact byte/character units for supplied fields; importer/source reviewer |
| Module/status | Target-supported create status and any explicit module overrides; source/tenant reviewer |
| Execution identity | Active Run Book, actual principal, read visibility and import privileges; core workflow |
| Semantic qualification | No-waiver target run, independent persisted readback and baseline preservation; QA and Expenses reviewer |

Until these pass, `check_issuer_readiness.py preflight` remains the authoritative blocking gate. This helper cannot manufacture reference evidence. Earlier one-off test waivers are not reusable qualifications.

## Developer testing

The development-only noship bundle contains the QA campaign policy and acceptance checklist in `tests/QA-HANDOFF.md`. Use the task test launcher for local regression validation. Target readiness remains governed by the checks above.
