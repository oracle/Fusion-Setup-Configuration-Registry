# Audit-list reference resolution

## Assignment-only delegation

For an explicit `AUDIT_LIST` Business Unit assignment-only request routed from
[the assignment skill](../../manage-expense-report-audit-and-receipt-rule-assignments/SKILL.md), apply its
[ora_reference_lookups.md](../../manage-expense-report-audit-and-receipt-rule-assignments/ora-resource/ora_reference_lookups.md)
controls at this resource. Require its exact owning-task template, fresh
baseline, complete current-request history and reference evidence, and a
preservation manifest proving all rule definitions and other members unchanged.
The definition-specific rules below apply to rule-definition mutations; their
lookups and defaults do not apply to unchanged retained definitions. Never
select this delegation from a populated child CSV alone or permit mixed
definition/assignment mutations. Unresolved assignment qualifications remain
blocking; this section grants no validation waiver or execution approval.
Core Data Loader owns the final immutable preview and later approval.

The implementation uses internal ADF components. The rule import mechanism and canonical flag input domain are source-backed. Currency choices use read-only public preflight. Source mechanisms do not prove selected environment values or live import success. Do not call a PVO, invent a REST path, choose the first match, or turn a UI list into an FND lookup.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_audit_list_currency | Currency supplied or monthly total criterion enabled | Exact MonthlyTotalCurrencyCode | GET /fscmRestApi/resources/11.13.18.05/preferredCurrenciesLOV/{CurrencyCode} through scripts/validate_currency.py; URL-encode the exact path key; onlyData=true; fields=CurrencyCode,CurrencyFlag,EnabledFlag; REST-Framework-Version=9; no finder or collection q filter | CurrencyCode, CurrencyFlag, EnabledFlag on the single item | Returned code must equal the requested code exactly; require Boolean CurrencyFlag=true and EnabledFlag=true, mapping task UI Y/Y predicates | Validated exact code, never display label | HTTP 404 or ineligible item requires correction. Mismatched/malformed item, auth/transport/server failure means unavailable; no collection fallback, fabricated receipt or automatic retry. Stop the affected candidate until verified |
| resolve_audit_list_flag_domain | Criterion supplied | Explicit criterion choice | Local closed-enumeration normalization; no live lookup required | Canonical Y or N | Exact code or explicit Enabled/Disabled choice; no unknown aliases | Enabled -> Y; Disabled -> N; no blank default | Reject off-domain/conflicting input before packaging. No server error behavior for bypassed arbitrary values is asserted |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Preflight unavailable | Record unavailable separately from an invalid value. Currency has no Confirmed FSM validation fallback, so stop that affected candidate until its exact-code verification receipt is available. Do not skip, fabricate a receipt or retry automatically. Known invalid, identity, key/audit and approval controls remain absolute |
| Currency source | CurrencyPVO selects monetary/enabled currencies. Its UI label combines code and name; do not impose a different public finder date policy |

Sources: SRC-CODE-AUDLIST-AMIMPL; SRC-CODE-AUDLIST-BU-PVO; SRC-CODE-AUDLIST-BU-EO; SRC-CODE-AUDLIST-BO-REF; SRC-CODE-AUDLIST-CURRENCY-PVO; SRC-CODE-AUDLIST-CURRENCY-PS; SRC-CODE-AUDLIST-ROOT-EO; SRC-CODE-AUDLIST-UI-PAGE. Exact links and authority boundaries: ../references/source-register.json.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AUDLIST_LOOKUP_CURRENCY | step | 4 | reference_lookup | success->AUDLIST_LOOKUP_FLAGS;failure->AUDLIST_ERRORS | AUDLIST_INPUT | stop | Currency supplied or monthly total criterion enabled |
| AUDLIST_LOOKUP_FLAGS | step | 5 | reference_lookup | success->AUDLIST_DEPENDENCIES;failure->AUDLIST_ERRORS | AUDLIST_LOOKUP_CURRENCY | stop | Criterion flags supplied |

Shared mechanism: SRC-CODE-MIGRATOR-HELPER, methods findByAltKey, updatePrimaryKeysInXML and readXML. Reviewed shared revision does not establish deployed-binary equivalence.

Currency preflight sources: SRC-REST-CURRENCY-CANDIDATE; SRC-CODE-CURRENCY-REST-BINDING; SRC-CODE-CURRENCY-REST-VO; SRC-CODE-CURRENCY-REST-VOIMPL; SRC-CODE-CURRENCY-REST-AM; SRC-CODE-CURRENCY-REST-AMIMPL.

Exact-item route: SRC-REST-CURRENCY-ITEM-26D. On cptcwxaqy the collection
lookup intermittently returned HTTP 500 with an incomplete CurrencyCode record;
the documented item route passed USD and AED checks. Use the item route as the
primary exact-code check, not as a retry after a failed collection call. The
underlying server fault is not repaired or diagnosed to a server stack here.

Run `python scripts/validate_currency.py --currency <code> --environment <env>
--properties <profile> --project-root <project> --output
<project>/artifacts/<new-receipt.json>`. It calls the governed REST client once,
retains the response under project exports and emits the existing RES-CURRENCY
receipt only after exact-code and Boolean eligibility checks pass.

## Customer workbook reference preparation

Before each customer workbook delivery, run `scripts/prepare_customer_workbook.py`
with the selected environment/profile and project output. It retrieves the
complete Currency collection through `core.fusion-api.rest-api-client` and
builds a fresh environment-bound catalog. Stop on unavailable, empty, ambiguous
or incomplete results. Currency filters remain monetary/enabled Y/Y, without
active-date filtering. No Business Unit lookup is performed. Revalidate selected
currencies against fresh same-environment evidence before packaging.
