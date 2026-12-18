# Manage Receipt Classes and Methods Reference Lookups

## Authority boundary

The supplied current task export is authoritative only for the four task-owned business objects and for its recorded environment and release. Cross-task references such as business units, bank accounts, payment systems, payment channels, currencies, and account combinations require separate target-valid evidence. A first match, similar name, database row, or unrelated existing setup is never an allowed substitute.

## Local Lookups

| Rule ID | Resolver | Runs When | Source Values | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| RCM.LOOKUP_PACKAGE | inspect_receipt_setup_package | Before every build or reconciliation | Template and current ZIP paths | Environment, release, task code, process status, metadata, members, headers, row counts, hashes | Exactly one completed AR_MANAGE_RECEIPT_CLASSES_AND_METHODS task; only the four registered CSVs; compatible template/current metadata | Validated package contract | Stop; report every violated package rule. |
| RCM.LOOKUP_CLASS | find_receipt_class_exact | Class collision check or child-parent resolution | Receipt class Name | Class row and immutable identity evidence | Exact Name match after preserving significant characters; no fuzzy, contains, or case-folded substitution | Exact baseline class or zero-match proof | Zero blocks child/update operations; one blocks create as a duplicate; many is corrupt or ambiguous and blocks. |
| RCM.LOOKUP_METHOD | find_receipt_method_exact | Method collision check or account/error parent resolution | Parent class Name and method Name | Method row plus effective dates and parent evidence | Exact class hierarchy and method Name | Exact baseline method or zero-match proof | Zero blocks child/update operations; one blocks create as a duplicate; many blocks. |
| RCM.LOOKUP_ACCOUNT | find_method_account_exact | Method-account create/update/end-date | Parent class, method, BuName, BankAccountName, CurrencyCode, StartDate | Full account row and sibling account evidence | Exact hierarchy plus all supplied business-key values | Exact baseline account or zero-match proof | Ask for missing key values; zero blocks update; one blocks create as duplicate; many blocks. |
| RCM.LOOKUP_ERROR | find_cc_error_mapping_exact | Card-error mapping create/update | Parent class, method, CcTrxCategory, CcErrorCode | Full mapping row and parent evidence | Exact hierarchy, category, and error code | Exact mapping or zero-match proof | Zero blocks update; one blocks create as duplicate; many blocks. |

Before returning zero-match proof for a method-account create, compare the same
class, method, BU, bank and currency without StartDate. Include active and
end-dated assignments and other operations in this request. FSM can update the
existing assignment when only its start date differs. Return FOLLOW_UP_REQUIRED
to choose an exact update or a different eligible assignment, not a create ZIP.
StartDate remains an exact locator for existing update/reconciliation work.

## Cross-task reference rules

| Reference | Accepted evidence | Match rule | Failure handling |
|---|---|---|---|
| Business unit | Target export, approved setup artifact, or controlled read-only resolver with environment identity | One exact active business unit name | Stop and ask for the exact target-valid BU. |
| Bank, branch, and bank account | Target bank-account evidence including ownership, currency, and effective status | One exact applicable bank account | Stop; never use the first account or copy an unrelated account ID. |
| Currency | Target-supported ISO code or explicit ANY where the selected design supports it | One exact code | Stop on blank, unsupported, or ambiguous values. |
| Accounting combinations | Approved target chart/ledger validation evidence | One valid combination for each applicable account role | Stop before preview; do not synthesize segments. |
| Payment channel and payment system | Target payment setup evidence compatible with the method design | One exact active compatible reference | Stop and request evidence; observed CSV codes are candidates only. |

## Lookup execution rules

| Situation | Required behavior |
|---|---|
| No current export for create | Creation may proceed only after the user supplies a fresh export for duplicate proof; do not assume the name is unused. |
| Multiple matches | Show the distinguishing business fields and ask one consolidated question; never choose automatically. |
| Business label maps to multiple observed codes | Ask for the exact business behavior rather than exposing an arbitrary code. |
| Parent is created in the same request | Resolve against an earlier parent create in the normalized candidate dependency order, then verify no baseline collision. |
| Lookup evidence has a different environment or release | Reject it for target resolution. |
| Read-only lookup fails | Stop before preview; do not fall through to database writes, direct REST writes, or guessed values. |

## Accounting validation evidence

The task-local resolver below, coordinated with shared reference validation,
resolves business accounts against the target BU's ledger/chart and retains its
authoritative lookup artifact.
Do not invent an endpoint, combination ID, report, or native vector. This task's
offline adapter verifies the resulting report's bindings; it neither queries GL
nor authenticates the external report. If the active route has no qualified
resolver, request approved target accounting evidence before preview/build.

Store one `prerequisites` item for each affected bank-assignment operation:
`entity=AR_RECEIPT_METHOD_ACCOUNT`, `field=AccountingCombinations`, the exact
`operationId`, and `status=satisfied`. Its `evidence` object must contain:

| Field | Contract |
|---|---|
| `environment`, `release` | Exact `ProcessEnv` and `ProcessRelease` from the current export. |
| `baselineSha256` | SHA-256 of that fresh current ZIP; refresh/revalidate the report when the baseline changes. This binding does not itself prove that the caller supplied a fresh export. |
| `targetKey` | Exact normalized class, method, BU, bank account, currency, and start-date key for this operation. |
| `source` | `kind=target-accounting-validation`, retained authoritative artifact `reference`, and that artifact's 64-character lowercase `sha256`. The workflow must verify the artifact and provenance, not manufacture a declaration. |
| `ledgerId`, `chartOfAccountsId` | Target accounting context resolved for this BU; internal evidence only, never ask the business user to supply IDs. |
| `roles` | An object keyed by exact `*CcidSegments` fields. For creates, cover every role with a valid value or justified optional non-applicability; for updates, cover every changed role. |

For a populated role require `status=valid`, one resolved positive
`codeCombinationId`, matching `ledgerId`/`chartOfAccountsId`, `enabled=true`,
`summary=false`, `detailPostingAllowed=true`, and `validForStartDate` plus
`validForEndDate` matching the requested effective period (blank end means open).
These are results of target validation, not unchecked customer assertions.
`nativeValue` is the exact 30-slot LF-delimited vector, with terminal LF, from
the qualified resolver. Native input must match its slots exactly; a display
input must match that vector's display representation. Do not derive segments
by splitting business text or searching an unscoped receipt-method export.

Cash, On Account, Unapplied, and Unidentified cannot be blank or not applicable.
Other blank roles require `status=not_applicable` plus a source-backed business
branch `reason`. Validate all conditional roles for the selected class/method;
the offline serializer does not infer those choices. Verify bank defaults before
materializing them as explicit design values and disclose their provenance.
Ask the business user only for unresolved roles. A valid combination absent from
the receipt-method export is supported when this target-validation report resolves
it; a combination copied from another BU is not validated merely by that copy.

Preserved, unchanged values on the exact existing assignment do not need a new
combination lookup for an unrelated update. An accounting reversal is a new
update with fresh reverse-operation evidence, not a reuse of forward proof.

## Executable accounting resolver

Run from the checkout root after confirming the selected environment and fresh
task baseline. Use the declared Core REST/auth route for these GET-only standard
REST resources: `finBusinessUnitsLOV`, `ledgersLOV`, `chartOfAccountsLOV`,
and `accountCombinationsLOV`. No SOAP, SQL, dynamic insertion, or bank/GL writes.

1. Export current COA configuration with
   `scripts/export_account_configuration.py --task-code GL_MANAGE_CHARTS_OF_ACCOUNTS_STRUCTURE_INSTANCES --data --project-id <project> --properties <approved-properties> --token-cache auto`.
   Supply the normal Task Level Export offering, area, output and polling flags.
   This thin wrapper records a SHA-bound UTC observation from the actual shared
   export run; never hand-author a successful receipt.
   For omitted accounts on a create, also run that wrapper with
   `--task-code CE_MANAGE_BANK_ACCOUNTS --data` and the same project/environment.
   Retain its bank ZIP and matching observation receipt.
2. Set `accountingApplicability[operationId][optionalField]` in the input design
   for each intentionally blank optional role, with its reviewed class/method
   rule and business reason. Mandatory roles cannot be waived.
3. Run `scripts/resolve_accounting_prerequisites.py --baseline <fresh-task.zip>
   --design <design.json> --coa-export <fresh-coa.zip> --properties
   <approved-properties> --output-dir <new-project-attempt-directory>`.
   Add `--bank-export <fresh-bank.zip>` when discovering omitted create accounts.
4. The script reads the active BU's primary ledger/COA, verifies the COA export,
   maps each enabled physical SEGMENT1..30 using its exported code/name, and
   matches complete vectors against paginated live combinations. It verifies
   enabled, non-summary, detail-posting and effective-date attributes. Unknown
   fields, flags, partial pagination, multiple matches or missing evidence fail
   before either output is written. A finite GL end date cannot satisfy an
   open-ended assignment.
   Bank default discovery uses exact bank name, BU, and the resolved primary
   ledger name in `CE_BANK_ACCOUNT_GL_ACCOUNT.csv`; validates the parent and
   Receivables bank use dates/currency; and records source member, field, ZIP
   hash, and observation time in the bound report's `bankDefaults`.
   `explicitDefaults` retains the same business values/source identity without
   volatile hashes/timestamps, so identical refreshed evidence does not change
   business-design confirmation. Never copy another BU's
   row or a receipt-method assignment. Asset, On Account, Unapplied, and
   Unidentified map to their corresponding mandatory receipt-account roles.
   Receipt Clearing, Remittance, Factoring, and Bank Charges are used only when
   applicable. Other roles without a qualified mapping require separate evidence
   or follow-up. No bank row/default means a question, not a guessed account.
   Explicit values/blanks are preserved, and updates never inherit create defaults.
   Only unresolved roles appear in the consolidated business follow-up.
5. Before adapter normalize/build, run the same script with `--baseline`,
   `--design <resolved-design.json>` and
   `--verify-report <accounting-validation.json>`. Verify the 24-hour freshness,
   report hash, operation bindings, baseline hash and roles. This retained
   evidence is a workflow record, not a cryptographic attestation of Fusion.
   Preserve the original observations; do not manufacture or edit them.

Outputs contain sanitized business GET responses, never credentials, properties,
cookies or OAuth headers. Report references are relative artifact names, not
laptop paths. Existing bank assignments are not GL validation evidence.
The resolver does not decide account-role applicability, broader method/bank
compatibility, cross-validation rules, or create nonexistent combinations. Resolve
those separately through the existing governed task design/prerequisite flow.
Bank defaults are proposals until live GL validation and design confirmation;
absence of a default never authorizes copying an unrelated assignment.

Documentation: [account combination LOV](https://docs.oracle.com/en/cloud/saas/financials/26a/farfa/op-accountcombinationslov-get.html)
and [account usage attributes](https://docs.oracle.com/en/cloud/saas/financials/26d/oadsr/CodeCombinationExtractPVO.html).
Verify the target runtime response; these documentation releases are API context,
not evidence that a later tenant exposes every required attribute.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RCM.LOOKUP_PACKAGE | decision | 30 | evaluate_result | resolved->RCM.LOOKUP_CLASS;unresolved->RCM.BLOCKED | RCM.DEPENDENCIES | stop | Every request. |
| RCM.LOOKUP_CLASS | decision | 31 | evaluate_result | resolved->RCM.LOOKUP_METHOD;unresolved->RCM.BLOCKED | RCM.LOOKUP_PACKAGE | stop | Every class create/update or child operation; no-op pass when class resolution is not needed. |
| RCM.LOOKUP_METHOD | decision | 32 | evaluate_result | resolved->RCM.LOOKUP_ACCOUNT;unresolved->RCM.BLOCKED | RCM.LOOKUP_CLASS | stop | Every method create/update or account/error operation; no-op pass when method resolution is not needed. |
| RCM.LOOKUP_ACCOUNT | decision | 33 | evaluate_result | resolved->RCM.LOOKUP_ERROR;unresolved->RCM.BLOCKED | RCM.LOOKUP_METHOD | stop | Every method-account operation; no-op pass otherwise. |
| RCM.LOOKUP_ERROR | decision | 34 | evaluate_result | resolved->RCM.DEFAULTS;unresolved->RCM.BLOCKED | RCM.LOOKUP_ACCOUNT | stop | Every card-error mapping operation; no-op pass otherwise. |
