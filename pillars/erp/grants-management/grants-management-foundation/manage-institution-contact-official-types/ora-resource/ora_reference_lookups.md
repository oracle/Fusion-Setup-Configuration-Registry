# Institution Contact Official Types Reference Lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_official_type_lookup | Before preview and independent readback | Selected authenticated Grants target and fixed lookup type ORA_GMS_OFFICIAL_TYPE | Apps Common Standard Lookups GET /fscmRestApi/resources/11.13.18.05/standardLookups/ORA_GMS_OFFICIAL_TYPE | LookupType, Meaning, Description, CustomizationLevel, ModuleId, RestAccessSecured | Require exact lookup type with CustomizationLevel E. Capture protected controls and distinguish a missing field from null | Exact parent and preservation baseline | Hold on a missing, inaccessible, ambiguous or nonextensible parent |
| read_official_type_codes | All code operations | Resolved parent, exact requested codes and Meanings | Apps Common Standard Lookups GET /fscmRestApi/resources/11.13.18.05/standardLookups/ORA_GMS_OFFICIAL_TYPE/child/lookupCodes. Read every page. Expand lookupsDFF when DFF is requested or needed for preservation. Use returned item self links for independent GETs | Exact code, Meaning, Description, EnabledFlag, StartDateActive, EndDateActive, DisplaySequence, Tag, returned item links and applicable lookupsDFF children | Match exact case-sensitive code under the selected parent. Compare complete collection and exact item evidence. Resolve one complete matching DFF child for an existing DFF target | Full code index, verified business values, remaining pages and safe returned links in runtime memory | Incomplete pages, ambiguous identities and mismatched evidence stop planning. Absence in a complete collection can support a create |
| read_official_type_item | Standalone read of one saved institution contact official type code after the complete collection is resolved | Exact saved LookupCode and returned self link from read_official_type_codes | Apps Common Standard Lookups GET of the exact returned item. Apply the documented code item read steps below | LookupCode and standard code fields | Require the exact saved code under the fixed parent and any returned LookupType to match. A 404 from a returned link that double-encodes spaces or apostrophes in the exact code permits one read against the singly encoded item path | Verified base lookup-code fields. Keep the selected GET path in runtime memory | Stop on a missing or ambiguous code, unsafe link, differing item identity, or failed fallback |
| read_official_type_dff_metadata | Any absent code or explicit DFF intent; refresh before each base POST and before the DFF continuation | Selected target and applicable requested, saved or deployed default context | Apps Common Standard Lookups GET /fscmRestApi/resources/11.13.18.05/standardLookups/describe. Resolve children.lookupCodes.children.lookupsDFF once for the initial batch. Follow the returned context describes and paginated context list for applicable contexts | API names, titles, writable flags, mandatory and FND_ACFF_IsRequired, concrete defaults, deployed types and lengths, value-set contract, enabled context codes | Resolve each requested field uniquely. Bind the metadata to the target and capture time. For each applicable context verify the exact enabled code and matching context describe | Applicable default and context describes, list of enabled contexts and explicit field mapping | Hold on missing, ambiguous, unsupported or incomplete deployed metadata. Preserve requested DFF intent |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Route and evidence | Apps Common Lookups owns preflight and selects the shared client with REST-Framework-Version 9. Bind reads to the selected environment, project, task and capture time |
| Complete state | Page until hasMore=false. Treat empty nonterminal pages, repeated pages and duplicate identities as incomplete. Include explicit null fields in evidence when needed for comparison |
| Returned links | Accept an exact returned self link on the configured HTTPS origin after checking resource and item identity. Follow the code read to the DFF child. Never guess a child key. Keep opaque URLs and ETags in runtime memory |
| Reconciliation | Recheck state before each write. Compare independent item reads and the refreshed collection against requested changes and protected business values, including omitted fields and prior rows. Normalize saved dates and sequence only for comparison |
| Parent-only operation | A lookup type text update requires the exact parent before preview and after PATCH. Its evidence does not require the code collection or DFF metadata |

## Code item read

1. Bind the active Institution Contact Official Types task, configured HTTPS origin and complete lookup
   snapshot. Run `scripts/plan_request.py --read-code '<exact saved code>'
   --project-id <project> --environment <environment> --target-origin <origin>
   --snapshot -`. Pass the snapshot as JSON on standard input. Use the planner's
   `read_operation` through Apps Common Standard Lookups and the shared REST client.
2. On HTTP 404 from the returned GET, add `failed_returned_get` to the same
   snapshot with `method`, `endpoint` and numeric `http_status`. The planner
   permits one fallback only when the returned item path matches the exact code
   with double-encoded spaces (`%2520`), double-encoded apostrophes (`%2527`),
   or both. It proposes the fixed lookup code collection path with the exact
   code encoded once, including any leading or trailing spaces. Stop if the
   fallback fails.
3. Pass an HTTP 200 result back as `item_readback` with `method`, `endpoint`,
   numeric `http_status` and the returned `item`. Retain `failed_returned_get`
   for verification of a fallback response. Return the standard fields only
   after `ITEM_READ_VERIFIED` and reuse the actually used GET path for this
   read if Fusion repeats the double-encoded link. Persist sanitized status and
   fields. Treat this evidence as read-only and retain the write workflows'
   independent item and approval requirements.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.PARENT | step | 30 | reference_lookup | resolved->GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.CODES;issues->GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.BLOCKED | GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.ROUTE | stop | Resolve the extant Standard Lookup using resolve_official_type_lookup |
| GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.CODES | step | 40 | reference_lookup | resolved->GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.DFF;read_verified->GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.READ_VERIFIED;not_applicable->GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.DFF;issues->GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.BLOCKED | GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.PARENT | stop | Read code state through read_official_type_codes. For a standalone code read verify the item through read_official_type_item. Lookup type text updates use the parent only |
| GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.DFF | step | 42 | reference_lookup | resolved->GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.DEPENDENCIES;not_applicable->GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.DEPENDENCIES;issues->GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.BLOCKED | GMS.INSTITUTION_CONTACT_OFFICIAL_TYPES.CODES | stop | Resolve applicable field and context evidence through read_official_type_dff_metadata for any absent code or explicit DFF intent |
