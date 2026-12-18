# Training supplier discovery

Use `scripts/supplier_search.py` for classroom supplier intake. Existing supplier,
classroom and instructor maintenance share the same selector and page validator.
This route is GET-only and does not create or update suppliers or security.
Preserve the active classroom draft and all supplied references while diagnosing reads.

- List: omit `finder`; never send an empty `Keyword` as list-all.
- Name/fragment: `finder=findByKeyword;Keyword=<nonblank user text>`.
- Exact resource number: `finder=findByTrainingSupplierNumber;trainingSupplierNumber=<number>`.
- Exact internal ID: `finder=PrimaryKey;trainingSupplierId=<positive integer>`.

These finders and their exact parameters must be advertised by the live supplier
`describe`. Keep finder syntax separate from URL encoding. Compare every supplied
stable selector against the returned identity, including when both ID and number
are supplied. A name search produces candidates, not automatic selection. Retained
references must be uniquely accessible and `ORA_ACTIVE` before a load is prepared.

Use bounded pagination, require consistent items/count/offset/hasMore, preserve
returned links when needed, and reject missing identities, repeated rows, a page
that does not advance, and an exhausted page bound. Transport, authentication and
malformed responses remain failures; never turn them into zero matches.

An empty unfiltered list is **unverified**. Report the response as such and offer a
nonblank name or exact resource number to verify. If an accessible known supplier
from this same workflow contradicts the empty list, retain both observations and
diagnose the disagreement; do not claim a global absence, remove permissions or
change tenant configuration. A validated named/number lookup with no exact match
can report no accessible match for that selector, not no suppliers in the tenant.

For classroom intake, call the CLI with `--state`, `--context`, `--assessment`,
`--evidence-root`, `--delivery`, `--output` and exactly one of `--list`, `--name`,
`--number`, or `--id`. It checks the current classroom prerequisite/template receipt
and principal, and returns supplier identity/title/status only. No optional supplier
may be silently dropped; retain it until selected, corrected or explicitly skipped.
