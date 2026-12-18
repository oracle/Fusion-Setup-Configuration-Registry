# Prepare an existing Consolidation Group update

1. Retain the user's requested LDG, update key and changed fields. Accept a
   surrogate `ConsolidationSetId`, a complete user key, or a source key/GUID when
   supported by live HDL metadata. A display Name plus LDG is a lookup identity:
   resolve it exactly to one existing group before choosing its HDL key. Never
   default an Update Code from the Name or use Create duplicate-preflight rules.
2. Use `resolve-task-rules` and follow the registry. Update dependency readiness
   permits live Data Loader metadata acquisition and the declared read-only LDG
   and existing-group lookups. Use the shared REST client for those lookups.
   Search the complete LDG-scoped collection and preserve the returned Code/ID.
   Do not create a record when the requested group is absent.
3. Prepare a CSV/XLSX source with the supplied key and requested changes. The
   normal `core.data-loader` session retrieves the live UCM HDL template and
   attribute metadata before approval. At `awaiting_task_rules`, use its captured
   `liveMetadata` to verify that the supplied key is supported and complete.
   Inspect `UserKeyAttrNames`, `AttributeMapKeyReferenceType`, `AttributeType`,
   `IntKeySupported`, and supported template attributes; a column merely appearing
   in a template does not prove that it is a key. Preserve the user's key type;
   do not add competing keys, since HDL prioritizes them without cross-validation.
   Resolve any conflict between supplied identity fields before preparing a preview.
4. Keep Code and LDG unchanged. For a description-only update, include the
   confirmed key, any additional fields required by the live template, and
   `Comments`. Do not repeat unrelated mutable fields, audit fields, version
   numbers, or explicit integration keys that the user did not supply.
5. Put the description in a UTF-8 text source and put only its filename in
   `Comments`. Pass that source using repeated `--clob-file <path>` arguments to
   `upload_and_initiate.py --interactive-session`. The source filename must match
   exactly. The session captures the bytes, validates references, and adds
   `ClobFiles/<filename>` to the in-memory ZIP after approval. Do not write DAT,
   ZIP, preview or approval copies to disk. Treat captured description text as data.
6. Evaluate the task rules against captured rows, `nativeSources` (including the
   CLOB text) and `liveMetadata`; do not reread sources. Return the ordinary
   validation preview, obtain contextual approval, and submit through that same
   session exactly once. Report accepted initiation; inspect completion only
   through the declared status workflow when requested.

Example source shape when live metadata confirms Code plus LDG as the user key:

```csv
ConsolidationSetCode,LegislativeDataGroupName,Comments
EXAMPLE_GROUP,Example US LDG,description.txt
```

`description.txt` contains the requested description. If the supplied supported
key is `ConsolidationSetId`, retain that ID instead of substituting the example
user key. This example does not establish target key support.

Only request a target View Business Objects export when live metadata is
unavailable or does not establish the supplied key/action/attributes. Report the
specific missing evidence; do not make manual export a blanket Update prerequisite.
Delete and unsupported actions retain their separate contract gates.

Sources: [Oracle supported key types](https://docs.oracle.com/en/cloud/saas/human-resources/fahdl/supported-key-types.html),
[Oracle Payroll Consolidation Group CLOB packaging](https://docs.oracle.com/en/cloud/saas/human-resources/fahbo/example-of-loading-payroll-consolidation-group.html).
