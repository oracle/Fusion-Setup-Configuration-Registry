# Qualified inherited Description readback

Profile: `pjo-inherited-description-cptcxcsqy-27a-20261201`.

Additional profile in 0.8.16: `pjo-inherited-description-end-date-27d-20261202`.

This is a saved-state comparison rule, not a new write capability or an import
exception. Preparation, captured validation, native dependencies, sparse-update
support, terminal-result requirements and approval gates are unchanged.

## Authority and qualification

The selected native source series is `FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64`:

The files below belong to the native component
`fusionapps/prj/components/projectsFinancials/control/financialPlanOptions/protectedModel/src/oracle/apps/projects/control/financialPlanOptions/protectedModel/entity/`.
These are provenance locators, not FSCR files or runtime URLs.

- `PlanTypeEOImpl.java`: Description setter at lines 984–986 stores the supplied value through `setAttributeInternal`.
- `PlanTypeEO.xml`: the parent exposes the translation entity accessor and TL association.
- `PlanTypeTranslationEO.xml`: Description lines 69–85 is `OA_TRANSLATABLE=true`; Language is declared at lines 87–101 and SourceLang at lines 102–114.

Framework implementation was not indexed in that source series. Declarative
metadata alone therefore did not qualify runtime propagation. On 1-Dec-2026,
fresh independent manual UI and approved FSM header-only updates demonstrated
the same blank-to-nonblank inherited Description behavior. Both before/after
exports had 2,325 rows across all eight members. Only the approved parent and
its existing US source/KO inherited Description values changed in the FSM
path; all other exported business and audit cells were preserved. Independent
UI reopen checks agreed. No exported answer was supplied to the preparation.

Qualification evidence is retained in the active acceptance project under
`all-remaining-011226`: source receipts, `postmanual-preservation.json`, and
`r21-a-postmanual/{postimport-preservation.json,stock-readback.json}`. The stock
comparator's two Description failures remain retained as defect evidence.
The approved terminal execution and acquisition receipts remain owning-workflow
requirements, not facts inferred by this pure comparator.

Evidence content hashes:

| Evidence | SHA-256 |
|---|---|
| Pre-manual complete export | `76bf32242454bcb9f54e8ccb1be5a4073f0c5293ccf03008ff1472736951b034` |
| Post-manual/pre-FSM complete export | `5a66ab6f097c24a50d0e303365a81ca76b392ec5a4284e7c2e4a6e523f61a3c4` |
| Approved Description-only FSM source | `966ac618456532399d9c92a21766a012478af17ae9c8bde5152a31a3a7df4a21` |
| Post-FSM complete export | `fbb058fcc5f1d137a0b20b3dacc2b42b1ba8e33499fa34341e84c8a7bdf9be31` |

## Exact supported comparison branch

- Native archive environment `cptcxcsqy`, release `11.13.27.01.0`; existing
  metadata/schema/type/path equality still applies to all three packages.
- Nonsponsored FINANCIAL_PLAN Budget, COST_ONLY, multicurrency Y, one COST
  option using Project Accounting calendar P. Other lifecycle branches require
  separate qualification.
- Exactly one existing parent; only its Description changes. Mandatory unchanged
  header cells may be present. No TL, option or other child delta is submitted.
- Old header Description is exactly blank. The new nonblank Description comes
  only from the approved submitted header, with existing 2,000-character limit.
  Names and text are not fixed to the runtime fixture values.
- Exactly one existing self-source TL row with Language=SourceLang=US. Its Name
  and blank Description equal the old header. Existing inherited rows qualify
  only if SourceLang=US, Name equals that header and old Description is blank.
- Before/after complete TL identity sets are identical and unique. No languages,
  parent links or rows are added, removed or reidentified.

The comparator derives only Description expectations from the approved header.
Its ordinary field loop still checks the expected value, every other TL field,
all other children and every unrelated parent. A custom old translation remains
strictly preserved. Independently sourced or ambiguous translations grant no
derivation. Missing propagation or unexpected actual text still fails.

Each expectation is exposed in `derivedTranslationFields` with full identity,
old value, approved/expected value, actual value, source language, match result
and qualification profile. There is no input flag or CLI switch to relax it.

Nonblank-old edits, clearing, other source languages, sponsored/Forecast/revenue
branches, other calendars/targets/releases, child updates and language lifecycle
changes remain outside this initial qualification. A matching comparison alone
does not establish terminal import success, independent acquisition or UI parity.

## Description with a finite end date (0.8.16)

Independent paired updates on 2-Dec-2026 qualified this additional branch:
native archive environment cpteehgqy, release 11.13.27.04.0; FINANCIAL_PLAN,
BUDGET, COST_ONLY, multicurrency N; exactly one existing COST option with
Project Accounting calendar P. Only header Description and EndDate change.
The old Description and EndDate are both blank; the supplied Description is
nonblank within its existing limit and the supplied finite EndDate is strictly
after the retained StartDate. No child delta is submitted. The established US
self-source and inherited-row predicates above still apply without change.

Retained qualification evidence under run MAT-02122026-123719 compares the actual
approved ZIP, complete before/after exports, manual counterpart and readback.
Only the two requested parent cells and the two inherited US/KO Description
cells changed; all other parents, children and audits were preserved. The saved
manual/skill business values agreed. The former comparator returned two
REQUESTED_OR_RETAINED_VALUE_MISMATCH findings because neither its target nor
its Description-only update mask covered this branch. This is a comparison
qualification correction, not a new write permission or field exemption.

| Evidence | SHA-256 |
|---|---|
| Complete pre-update export | aa50bb16273d0ab84f72b427a4b6f7de25d1df0f19ea3b5fe778e5459f909328 |
| Approved sparse update | 49bfaf1d599afc81bc875ec51cbd4004521b0bf446b5b105f4e5f609015a2b68 |
| Complete post-update export | 5bfb8a1eaffb60cdea3554e34199bd8c8302e1c063629eb9b28be676f54d1820 |

The old target's Description-only multicurrency-Y profile remains unchanged.
On the additional target, Description-only, multicurrency-Y, pre-existing finite
end dates, extra changed header fields, explicit children, custom translations,
other calendars/classes/modes/releases and language identity changes remain
outside qualification. Runtime text and record names are never hardcoded.
