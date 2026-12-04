# Operating contract and qualification limits

This reusable summary describes the delivered software contract. It contains no source-code excerpts, environment identifiers, export process identifiers, database query results, or deployment configuration samples.

## Package contract

The [package schema reference](package-schema.json) records the exact metadata and CSV member inventory, field order, entity keys and types. Assisted preparation requires fresh same-task template and baseline files. Dates in business input use ISO YYYY-MM-DD; the observed CSV calendar date format is the baseline-supported YYYY/MM/DD format. Assisted preparation must preserve metadata bytes and unspecified values and verify preservation before import.

## Support boundaries

- Parent creation and same-key updates are the intended operations. An update of an evidence-unresolved field requires the existing exact, informed operation override and subsequent routed approval; this is not ordinary qualified update support.
- Date and language keys cannot be changed as ordinary updates. Delete and key-changing end-date are unsupported.
- DFF changes, translation creation and provenance changes fail closed. Stored values do not establish deployed configuration or defaulting rules.
- The parent-period validator rejects names exceeding the declared 60-character ceiling. Multibyte database semantics remain unqualified; passing the ceiling does not guarantee Fusion acceptance. The pure validator checks overlap/continuity on a complete normalized baseline; checking that the prepared ZIP matches that input remains assisted.
- Offline tests prove local parent-period rule behavior, not live acceptance, idempotence, rollback, translation propagation or atomic import.
- Live execution is restricted to the [supervised, fresh-login and private-destination workflow](execution-safeguards.md). The shared cache does not verify the requested Fusion account, and the export writer does not enforce a project root or no-overwrite policy. This task avoids cache reads and confines writes through mandatory assisted preconditions; it does not claim those providers are generally repaired. Unattended execution and untrusted/shared output directories remain outside the supported route.
- The existing Loader can retry initiation once after HTTP 400/action error `27503`, with the same uploaded content but without `runID` and `runBookTaskCode`. This task requires disclosure and consent within the normal load approval. The active Run Book remains local context; backend association on that fallback is not guaranteed. If the fallback is unacceptable, submission stops; there is no task-local retry-disable mechanism.
- Evidence source identifiers in the schema reference are provenance references, not shipped source documents. Retain project-specific evidence in the authorized project workspace and verify applicability before use.

## Public references

- [Using Revenue Management](https://docs.oracle.com/en/cloud/saas/financials/26d/fafrm/using-revenue-management.pdf)
- [Export and Import CSV File Packages](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html)

Rechecked on 18 November 2026: 26D is the latest accessible documentation found for these topics; the 27A Financials books index could not be retrieved. They do not establish parity with a later target release; verify the current release documentation and fresh metadata during implementation.
