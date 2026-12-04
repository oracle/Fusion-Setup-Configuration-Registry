# Payables DFF parent metadata and native package preparation

This workflow uses the current task export and the defaults declared in this
skill's SKILL.md. Do not fall back to browser or computer-use navigation, a
metadata-reading UI workflow, or an undocumented API.

## Resolve identity and parent values

Default omitted ApplicationId to `200` within Payables scope. Derive the exact
DFF code from the unambiguous documented business-object/table mapping in
SKILL.md. Do not ask the user to repeat either. Preserve explicit identities
and resolve conflicts; never relabel unrelated application rows in the export.

Find exactly one native parent matching ApplicationId and DescriptiveFlexfieldCode
in a successful current-data task export. Preserve that entire row, including
actual Name, Description and Delimiter and their explicit blanks. Missing
headers, malformed rows or duplicate matches are errors, not absent parents.

When that parent is omitted, read the **Native parent metadata defaults** JSON
and **Documented Payables DFF tables** in SKILL.md. Take Name from the matching
inventory label before the em dash. Format Description with the declared Name
template and use the declared Delimiter. Do not make the user supply these
fields or choose values outside those rules. Unknown or ambiguous mappings
block preparation. The helper reads the rules directly from SKILL.md; no
parallel catalog or browser evidence file is used.

Record provenance as `Derived — Payables SKILL.md parent metadata defaults`,
with the skill path/version, separately from current exported metadata. Derived
fields may update the existing DFF's header; include them in the normal reviewed
blueprint and exact-artifact approval. They are not a claim about the target's
previous values or Oracle-seeded registration metadata.

Parent derivation supplies serialization fields only. It does not prove task
membership, assignments, empty global/context scopes or free columns. Keep the
baseline resolver's complete current assignment checks. When export-omitted
scope evidence is needed, consume supplied current setup-page observations;
never navigate the page yourself. Request only missing business scope or
assignment evidence, not technical parent fields.

## Native parent rows are required

Include the selected existing DFF's native row in
`FND_APP_DESCRIPTIVE_FLEXFIELD.csv`, even when it was absent from the export.
Preserve a current exported parent in full. For an export-omitted parent,
populate the resolved identity and SKILL.md-derived Name, Description and
Delimiter in the original declared headers. Leave server audit fields
unpopulated. This represents the existing registered DFF; it does not create
its registration or invent audit values.

Run `scripts/prepare_native_parents.py` before Data Loader capture. It adds a
missing selected root row without replacing existing rows, then checks every
dotted native foreign-key group, including context, usage and page parents,
against its CSV. Missing, ambiguous, blank or mismatched keys block output.
It does not synthesize contexts or other parents to repair broken links.
Preserve native metadata, headers, original rows and unrelated member bytes.
After Data Loader capture, evaluate the captured native sources only; do not
reread files or rerun the helper while approving a retained session.

```bash
python3 pillars/erp/financials/payables/manage-payables-descriptive-flexfields/scripts/prepare_native_parents.py \
  --project-root project/<project> \
  --baseline project/<project>/exports/<current-task-export>.zip \
  --candidate project/<project>/exports/<candidate>.zip \
  --environment <confirmed-environment> \
  --dff-code <derived-code> \
  --output project/<project>/exports/<candidate-with-parents>.zip
```

The helper performs local derivation, preparation and parent validation only.
All source and destination ZIPs must resolve under the selected project's
`exports/` directory. The helper uses POSIX directory-relative no-follow I/O
and exclusive file creation, rejects path/link escapes and overwrites, and
removes a partial output if serialization fails. Hosts lacking these file
operations receive an explicit capability error; no weaker fallback is used.
The calling workflow owns environment/currentness checks, design validation,
assignment coverage and import approval. There is no browser fallback.

After approved import, inspect data-set errors and FSM ProcessLog. A missing-
parent/skipped-target warning is not successful target creation. Verify the
exact target change by read-back before deployment; a Succeeded badge alone
is insufficient.
