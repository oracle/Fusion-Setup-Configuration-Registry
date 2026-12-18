# Existing-selection primary-key update

The task owner supplied the model rule for updates: fetch the existing record
with GET and use its PK in the FSM CSV import. Product REST **reads** are
permitted for this update identity/reference/readback phase. Every write stays
with `core.data-loader` FSM import; no REST PATCH/POST/DELETE, ADF_VO or HDL load
is selected. Selection deletion is unavailable pending the model-side ER; its
number was not supplied.

## Core GET acquisition

Use `scripts/profile_identity_get.py`. It invokes the public Core REST CLI at
`core/fusion-api/rest-api-client/scripts/fusion_rest_client.py` as a subprocess;
it never imports Core's private `rest_client_common` or `fusion_auth` modules.
This is the same service boundary used by the Global Human Resources Document
Types adapter.

The adapter fixes the method to GET, permits only the identity endpoints below,
sets a 60-second request timeout, uses the managed `auto` token cache, disables
browser opening, and bounds any no-browser callback wait to one second. It
supplies no body, access token, authorization header, service override, or
caller-selectable Core option. Standard cache validation, origin enforcement,
HTTP handling, and the Core client's documented single GET retry after a
rejected cached token remain owned by `core.fusion-api.rest-api-client`; the
pillar adapter performs no retry or login itself. Missing or unusable
authentication returns a sanitized prerequisite failure without a browser
fallback. No token is passed on a command line, returned in evidence, or
persisted by this adapter. The unsupported `--cached-only` option is not used.

These profile resources and fields were observed in earlier authorized backend
reads in this session; they are an internal model contract, not presented as
public Oracle REST documentation:

| Purpose | GET path |
|---|---|
| Exact profile search | `/hcmRestApi/resources/11.13.18.05/hrDocumentTypeSecurityProfiles?q=Name='<escaped exact name>'` |
| Parent settings/identity | `/hcmRestApi/resources/11.13.18.05/hrDocumentTypeSecurityProfiles/{DocumentTypeSecurityProfileId}` |
| Complete selections | `/hcmRestApi/resources/11.13.18.05/hrDocumentTypeSecurityProfiles/{DocumentTypeSecurityProfileId}/child/documentTypes` |
| Exact destination reference | `/hcmRestApi/resources/11.13.18.05/hrDocumentTypesLOV?q=DocumentType='<escaped exact name>'` |

Require exactly one profile, a matching parent item, all child pages and one
destination in the requested country. Pagination requires boolean `hasMore`,
advancing offsets and a terminal page; an error is never absence. Keep IDs as
positive integral strings without float conversion. Verify each child's
parent FK, reject duplicate PKs/logical selections and preserve global scope
as blank legislation. Parent GET flags are booleans and its rule is
`IncludeExclude` (`I`/`E`).

The [current Oracle document-type LOV reference](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-hrdocumenttypeslov-get.html)
documents destination fields and pagination. The current unversioned HCM REST
guide was updated October 2026 when checked; no corresponding public
profile/selection resource page was located. The task-owner update direction
and fresh model GET evidence establish this task's PK mapping.

```bash
python3 -B pillars/hcm/hcm-security/hcm-security-profile/manage-document-type-security-profile/scripts/profile_identity_get.py \
  --project-root "project/<project-id>" --environment "<configured-environment>" \
  --package "<project>/exports/<native-task-source.zip>" \
  --profile-name "<exact-profile>" --new-document-type "<requested-type>" \
  --output "<project>/exports/<run>/identity-evidence.json"
```

Capture time, target, source ZIP hash, Core request/response hashes, parent
settings, **all** existing selections and destination references are written to
one new project-local evidence file. The builder requires evidence no older
than 30 minutes. The active Run Book target, requested environment and trusted
Core configuration must agree before reads.

## REST-to-FSM mapping

| GET field | Native FSM field | Meaning |
|---|---|---|
| Parent `DocumentTypeSecurityProfileId` | Parent/child `DocTypeSecurityProfileId` | Existing parent PK, unchanged |
| Child `DocumentTypeSecurityProfileDocumentTypeId` | Child `DocTypeSecProfDocTypeId` | Existing selection PK, unchanged |
| Child's current `DocumentTypeId` | Child `DocumentTypeId` | Preserve for every sibling |
| Destination `DocumentTypeId` | Selected child `DocumentTypeId` | Requested new document-type reference |
| Destination `DocumentType` | Selected child `DocumentTypeName` | Requested new document-type name |

The selected child PK is **not** the document-type reference PK. Preserve the
existing native `GroupingKey` as source correlation; PKs identify the existing
record. Do not regenerate IDs, replace the selection PK with the destination
type ID or use the new name to create another row. Populate sibling PK cells
from the same complete GET to retain their existing identities; every sibling
business field remains unchanged.

This scoped updater preserves legislation/country. An explicit different
destination country is rejected. `CountryName` is read/display evidence; it is
not automatically copied into `TerritoryShortName`. No country mapping or
unrelated CSV field is invented.

## Offline native package preparation

```bash
python3 -B pillars/hcm/hcm-security/hcm-security-profile/manage-document-type-security-profile/scripts/fsm_selection_update.py \
  --project-root "project/<project-id>" --environment "<configured-environment>" \
  --package "<project>/exports/<native-task-source.zip>" \
  --identity-evidence "<project>/exports/<run>/identity-evidence.json" \
  --profile-name "<exact-profile>" --document-type "<existing-type>" \
  --legislation-code "" --new-document-type "<requested-type>" \
  --output-zip "<project>/exports/<run>/selection-update.zip" --dry-run
```

Use `""` only for an explicitly global source row. Omit `--legislation-code`
only when the source name resolves to exactly one country. Remove `--dry-run`
after local checks pass to create the native package. This is local file
preparation, not import approval.

A retained native task package may supply layout and baseline if its complete
profile settings/selection business values agree with the fresh GET. Its hash
must match the GET receipt. Refresh through shared export when that comparison
or the native schema fails. A current GET that disagrees with the old export
must not be overwritten from the old snapshot.

The builder includes only the exact selected parent and all its children,
populates verified PKs, changes one existing selection's document-type reference
and retains other cells. It preserves metadata bytes, member/header order, BOM
and newline convention, and rejects overwrites. Dry-run writes nothing.
The output receipt includes the expected after-state and archive/evidence
hashes. Bind that exact ZIP to the unchanged Core Data Loader FSM session,
captured Task Hook validation, preview and approval.

## Verification

On requested post-import verification, repeat the same Core GET capture with a
new evidence path. Compare parent ID/settings and the complete selection set by
PK: the selected **same** PK must hold the requested destination ID/name/country;
every sibling PK/value and the selection count must match. No missing/new child
PKs are allowed. `fsm_selection_update.verify_update` compares the frozen
receipt's `expected_after` with this new GET evidence and reports each identity,
setting and complete-row-set check. A successful import job or equal row count alone does not prove
an in-place update. Do not replay an import or perform a compensating add/delete
when verification is incomplete or fails.
