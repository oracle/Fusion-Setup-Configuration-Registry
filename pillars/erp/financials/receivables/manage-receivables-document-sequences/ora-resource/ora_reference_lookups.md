# Receivables document sequence reference evidence

Select the active core/shared read-only execution route first. The paths below describe observed resource contracts; they are not independent authorization or a task-owned HTTP client. Refresh current resource describe and applicability for the selected target/release. Keep raw responses and safe provenance in the project. A read proves identity/existence only, not import matching or field acceptance.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_document_sequence_by_exact_name | Create absence or existing target inspection | Explicit exact name and selected environment | GET /fscmRestApi/resources/11.13.18.05/documentSequences with finder NameFinder and parameter Name; encode through the selected client | Name, DocSequenceId, ApplicationId, StartDate, EndDate, CreatedBy, CreationDate and applicable business fields; expand assignments,businessUnitAssignments,ledgerAssignments,legalEntityAssignments | Require complete parent pages and complete child collections. Create needs zero exact results; existing target needs one exact name with consistent exported application/dates | Saved absence or unique-parent evidence | Zero blocks existing-target selection; multiple/missing/incomplete responses block selection |
| find_document_sequence_category_by_code | Assignment category check | Explicit category application and code | GET /fscmRestApi/resources/11.13.18.05/documentSequenceCategoriesLOV with CodeIdFinder; parameters ApplicationId and Code | Code, Name and ApplicationId | Exactly one complete exact-code/application result | Existing category identity | Stop and clarify; never create a category implicitly |
| verify_document_sequence_assignment_scope | Cross-parent conflict check | Explicit application/category/method/determinant context and full task export | Selected workflow's supported complete assignment-scope read, including every relevant parent and nested page; cross-check the export coverage | Parent identities and complete child identity/method/determinant/date fields | Prove complete coverage and inspect every matching interval across parents; missing properties are unknown, not null | Core-owned completeness receipt naming exportSha256, complete, applicationId, categoryCode, methodCode and determinantValue | Stop on missing coverage, mismatched dimensions or a conflict |

The helper consumes response files with path/hash/environment-fingerprint evidence references. Parent evidence includes an explicitly present null DeterminantType and all four expanded child collections. A missing determinant property cannot establish generic scope. Preserve source responses; do not fabricate a complete flag or a receipt from a partial/name-filtered result. A local file hash proves stable bytes, not that an author is trusted or a query was correctly scoped; the selected workflow owns that evidence check.

Category ApplicationId and the parent's application are checked in their respective contexts. This helper implements the explicitly established same-application case only; differing applications require a separately qualified mapping rather than coercion. This limit is not a universal product restriction inferred from similar names. REST child verification uses the advertised CategoryApplicationId for the requested category/application, DocSequenceAssignmentId for outcome identity and the requested method/determinant/dates. Before live use, retain the selected target's mapping evidence and test the exact requested combination. No new ID becomes a CSV column.

Optional determinant/method fields must be present in evidence even when their value is null. A missing field is not an empty CSV key. Child collections can overlap: preserve the complete per-collection ID/value/placement maps, check consistent common identity fields and do not sum overlapping collection counts. The qualified generic assignment path permits only its one intended new generic child; an extra child or new placement in another collection fails even when the generic CSV looks unchanged.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DOCSEQ.REFERENCES | step | 30 | reference_lookup | resolved->DOCSEQ.DEFAULTS;blocked->DOCSEQ.ERROR | DOCSEQ.DEPENDENCIES | stop | After selecting qualified read-only contracts for this request |
