# Reverse design from sealed evidence

Use this route only when the governing workflow independently produces and
admits an `fscr-sealed-reverse-origin-v1` receipt and records its actual digest.
The receipt supplies historical evidence, never execution authority. A digest
computed from a caller-authored replacement is not governing admission.

```text
python scripts/product_codes_protocol.py normalize-reverse --template <fresh-template.zip> --baseline <fresh-current.zip> --snapshot <fresh-references.json> --environment <selected-environment> --project-root <project-root> --origin-receipt <admitted-origin.json> --expected-origin-receipt-sha256 <governing-recorded-digest> --blueprint-output <new-reverse-blueprint.json> --preview-output <new-reverse-preview.json> --requirements-output <new-reverse-requirements.json>
```

This command writes design JSON only. It does not serialize a candidate, even
in memory. Review its exact update operations and obtain separate design
confirmation before the ordinary `build`, independent `validate` and
`determinism` steps. Use fresh current/template exports and complete destination
lookups under the ordinary preparation deadline. Each reverse is a new load
with its own exact-artifact Data Loader approval.

The receipt binds task, project, environment, original/current source manifests,
the verified forward request, retained reservation provenance and a verified
predecessor's sealed postimage. That predecessor's export digest must equal the
forward baseline digest. Its records specify complete code identities and only
the changed fields' literal before/forward values. Requirements independently
identify each forward operation. The helper derives exact reverse operations,
requires fresh current values to equal the verified forward values, and refuses
missing or duplicate targets, key changes, unsupported fields and explicit
clears. No CREATE deletion or extra row authority is inferred.

Historical setup ZIPs, workbooks, snapshots and raw lookup responses are digest
provenance only; the helper reads retained JSON and the explicitly supplied new
current preparation sources. The governing workflow qualifies all current CSV
bytes against complete verified evidence before admission. It must fail on
unrelated changes rather than grant a row exception. Receipt time is the honest
derivation time, not a refreshed date on historical evidence.

Native validation retains `reverseOriginReceipt` and the existing
`fscr-public-reverse-update-proof-v1`. The governing workflow must match both to
its actual admission. After preapproval sealing, retained-artifact integrity
checks and `reconcile-from-plan` use the ordinary memory-only handoff; they do
not replay preparation sources. Original forward ledgers, seals and approvals
remain unchanged. The legacy `rollback` helper reopens historical inputs and
builds a ZIP immediately; it is unsuitable for this confirmation-first route.
