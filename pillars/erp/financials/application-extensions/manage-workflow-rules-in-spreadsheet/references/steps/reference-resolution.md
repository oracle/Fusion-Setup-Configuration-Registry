# Resolve business references before SRC preparation

Use this step only when the consumer requests target-environment resolution of
policy names. It is a read-only preparation route, separate from upload and ESS.
It does not require spreadsheet acceptance or an active Run Book for its GETs;
those gates remain required for later Fusion submission. Do not inspect grants.
Declare the selected product's configuration/security requirements normally.

The registered Labor Schedule Cost Distribution Derivation contract is
`pillars/erp/project-financial-management/project-costing-base/references/workflows/labor-schedule-cost-distribution-derivation/reference-lookups.json`.
Other workflows require their own reviewed contract and adapter coverage.
Product names and IDs belong only in the untracked project, never in this contract.

Use `scripts/reference_lookup.py` with the registered `--profile`, exact
`--organization-name`, exact `--expenditure-type-name`, current
`--effective-date YYYY-MM-DD`, selected `--expected-environment` and sanitized
`--expected-origin`, initialized `--project-root` and fresh project-artifact
`--output-dir`. Run `--dry-run` first; it neither authenticates nor calls Fusion.
Then run the same command without `--dry-run` under the user's lookup request.

The helper delegates GET, HTTPS target enforcement, OAuth trust and the private
external token cache to `core.fusion-api.rest-api-client` and
`core.auth.fusion-oauth-authentication`. Only one cached-token 401/403 refresh is
allowed. It performs no POST, PATCH, DELETE, SQL execution or fixture creation.
Authentication may require interactive SSO; use Chrome only for that interaction,
then resume this direct core client. A different configured origin/name blocks
before authentication. Do not change trust or scopes to bypass a failed read.

Resolve organization `Name` and fixed `PA_EXPENDITURE_ORG` classification through
HCM `organizations`, using `effectiveDate` and verifying returned effective start
and end dates. Resolve `ExpenditureTypeName` through `expenditureTypesLOV`, using
the unique `ExpenditureTypeId` and returned effective dates. Identifiers are text
in the SRC condition and `hold` action; do not store names or classification IDs.
Match exact returned names and classification; require a positive numeric ID.
Read all pages, at most 100 pages of 100 rows; missing/inconsistent pagination,
repeated pages, invalid dates, no match or multiple distinct IDs block the
affected reference. Zero visible matches does not prove global absence.

`lookup-plan.json` and `reference-bindings.json` retain target, timestamp,
effective date, contract hash, projected rows, request queries, page hashes and
safe HTTP statuses. Never persist tokens, authorization/cookie headers, login
parameters or raw error bodies. Authentication/transport failure, API failure,
input ambiguity and page-limit timeout remain distinct diagnostics. Preserve
partial reference results and return nonzero for any unresolved reference.
Register outputs and append project run/token records through normal persistence.

Only `status: resolved` can supply IDs to executable preparation. Keep the
policy hash and business-rule interpretation separate; resolution alone does
not approve policy, test isolation or rule replacement. Continue to document-to-
JSON preparation with source evidence referencing this exact receipt/hash.
The existing Windows/non-approval preview boundaries remain unchanged.

The organization contract uses Oracle's current unversioned
[HCM REST guide](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-organizations-get.html),
which publishes the effective-date and classification filters. The expenditure
type contract uses the latest available [Projects 26D REST guide](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapap/op-expendituretypeslov-get.html).
These source contracts do not establish the actual target release or privileges.
