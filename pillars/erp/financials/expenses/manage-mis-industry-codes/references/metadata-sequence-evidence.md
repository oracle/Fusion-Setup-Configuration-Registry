# MIS metadata sequence contract

The descriptor opts into the existing export-local NodeSequence policy. The
sequence belongs to each export's XML-file and hierarchy-level ordering. It is
not a permanent business-object identity. Same-task exports observed both type
then code and code then type sequencing, with unchanged paths, headers and types.

Require positive integer sequences and reject collisions within one XML file
and hierarchy level. Keep exact task, environment, release, member inventory,
entity paths, ordered headers, types, relationships and business keys enforced.
Preserve the selected baseline metadata bytes when generating a candidate.

| Entities | XML file |
| --- | --- |
| ORA_FINANCIALS_GENERIC_LOOKUP_TYPE and its translation | FUN_APP_GENERIC_LOOKUP.xml |
| FUN_APP_GENERIC_LOOKUP and its translation | FUN_APP_GENERIC_LOOKUP_CODES.xml |

Reviewed evidence identifiers:

- SRC-MIS-FSM-SEQUENCE-PRODUCER: framework export metadata assigns sequence during traversal.
- SRC-MIS-FSM-SEQUENCE-CONSUMER: import groups sequences by XML file and hierarchy level.
- SRC-MIS-LOOKUP-XML-GROUPS: generic lookup migration source resolves the two XML groups above.

Primary source captures, exact native export comparisons and provenance stay in
private development evidence. Framework captures describe the reviewed component
mechanism; exact deployed framework revision parity is not asserted. Same-release
task exports independently establish the observed variability. No private URLs,
source excerpts or environment values belong in this distributable document.

This metadata policy changes no business value, input workbook, default, rule or
import permission. It does not alter an existing run, approval, candidate or
source archive. A historical run requires an explicitly qualified tester route
that preserves original authority and replays its original requirements. Never
rewrite exported XML, infer a successful import from metadata acceptance, or
resubmit a completed load to resolve a verification-only mismatch.
