# Executable SIC setup workflow

This nested task maintains SIC codes for corporate-card transaction classification.
It creates a code under the existing EXM_SIC_CODE lookup type; it does not create
expense types or change card-to-expense mapping rules automatically.

1. Select the implementation project, target environment and approved external
   OAuth properties through the router and core authentication. Reuse this task's
   source-backed route; no pod, token, reference-set ID or release is hardcoded.
2. Collect current references using `scripts/sic_setup.py collect --repo <repo>
   --project <project> --properties <external-properties> --environment <name>
   --base-url <https-origin> --output <project-exports/new-references>`.
   This selects the public providers used by the core REST client for GET only, framework version 9,
   and complete pagination. It reads the exact SIC type, reference sets and the
   returned lookupCodes collection with expanded DFF identity. No UI or database
   fallback is supported. The helper freezes the selected properties in memory
   and checks their fingerprint before authentication, reads and retry. It uses
   `fusion_auth.read_properties`, `get_access_token` and the REST provider's
   `props_with_scope_property`, `build_url` and `request_bytes`; no private core
   helper is called. Core owns origin/redirect checks, the private external token
   cache and the single authentication refresh after a 401/403. A changed profile
   stops collection. A failed or partial read is a blocker, not absence.
3. Obtain current-data and template exports for this exact task through
   shared.setup-export.task-level-export. Keep both immutable in project exports.
   A zero-row current export is valid: the source filters seed/unmodified records.
   It is not proof that the destination contains no codes. Meaning comparison preserves
   literal case; destination collation remains subject to Fusion validation. Use the complete REST
   snapshot to reject duplicates. Record the export's ProcessEnv against the
   selected authenticated destination; never assume an environment label equals it.
4. Prepare the workbook with `scripts/sic_setup.py prepare --repo <repo>
   --project <project> --environment <name> --base-url <https-origin>
   --input <workbook-or-csv-or-json> --references <snapshot.json>
   --template <template.zip> --baseline <current.zip>
   --export-environment <verified-ProcessEnv> --output <project-exports/new-candidate>`.
   Supply `--retarget-confirmed` only when the user selected a target different
   from the workbook. Create intent must be explicit in the active request.
   Exact set codes take precedence over unique labels. A supplied view must match
   the live SIC view; an omitted view is resolved from its unique type. Never
   default set/view IDs. Snapshot freshness is one hour, a local evidence policy.
5. Review preview.json and candidate-validation.json. The binding records input,
   source pair, reference snapshot and candidate hashes. Recheck references and
   immutable bytes at the final Task Hook/Data Loader preflight. Changes require
   a new candidate and approval. Parent/translation CSVs stay header-only for code
   creation; preserve metadata and trailing blanks exactly. Code creation has no
   qualified automatic deletion or rollback; do not claim atomic import behavior.
6. Continue only through the active Run Book and `core.data-loader`. Follow its
   exact preview, approval, single-submission, diagnostics and status contracts.
   This task never POSTs imports or creates Run Books directly. Failed/unknown
   outcomes must not be retried automatically.
7. After successful processing, obtain a fresh exact-task export and run the
   adapter's `reconcile` with the before package, candidate, blueprint and
   requirements. Collect a fresh REST snapshot and run `sic_setup.py verify
   --before <before-snapshot> --after <after-snapshot> --binding <candidate-binding>
   --output <project-artifact/report.json>`. Verify every requested business field
   and preservation of existing codes. Report API processing, saved setup and
   Run Book progress separately. Missing requested fields cannot be called PASS.

For updates, use the adapter's normalize/build/validate/reconcile workflow against
an exact current exported target, resolve the same complete destination identity,
and preserve omitted fields and dependent package context. The workbook helper
currently accepts create only and fails closed for update requests. It does not
imply that Fusion prohibits updates. Never change key or audit values.

Portable commands accept selected paths; secrets and customer values belong only
in approved external auth storage or the ignored project workspace. This skill
ships no tenant data. Developer test artifacts remain in the area's noship bundle.
