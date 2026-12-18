# Delete an existing Consolidation Group

1. Select the existing implementation project and active Run Book through the
   router. Classify the operation as Delete. Retain the supplied LDG and record
   identity; reuse an unambiguous LDG from the established task context. Never
   use Create defaults or create-duplicate rules for deletion.
2. Resolve task rules, then run the declared exact LDG lookup and
   `resolve_existing_consolidation_group_by_ldg` through the shared REST client.
   Match all supplied identity fields exactly within that LDG with complete
   paging. Require exactly one existing row; reject absent, conflicting, or
   ambiguous identities. A name plus LDG is a lookup identity, not a claim that
   Name itself is a supported HDL key.
3. Prepare a source CSV containing the supplied supported key, or the exact
   resolved `ConsolidationSetId` when the user supplied only name/LDG. Prefer one
   complete key type. Do not combine competing keys: HDL prioritizes them without
   cross-validating. Include additional identifying attributes only when required
   by target metadata. Omit Name, Comments, audit fields and effective dates
   unless the confirmed delete contract specifically requires an identifying field.
   Never cascade to payrolls, payroll runs or other referring objects.
4. Start the existing Data Loader session with the source, exact task context,
   sequence, `--business-object PayrollConsolidationGroup --operation delete`.
   This mode requires a standard `ADF_VO` CSV. It captures rows as `DELETE`
   directives in memory; it creates no DAT/ZIP before approval. An existing XLSX
   source instead uses `DataLoaderAction=DELETE`; native DAT uses its own DELETE
   directives. Do not mix MERGE and DELETE for the same record.
5. At `awaiting_task_rules`, inspect the retained `liveMetadata` template,
   `objectType`, `components`, and `attributes` to confirm the exact component
   supports Delete and the selected key is complete. Use an explicit returned
   delete-capability indicator or supported-action list whose semantics establish
   deletion, or supplied target View Business Objects component details. Record
   the exact evidence in the rule result. A key, template column, generic
   `ADF_VO` type, Data Loader CLI option, or a sample DELETE row alone does not
   establish component deletion support. Missing, conflicting or disabled
   capability blocks approval; request only the missing component action/key
   evidence if live metadata cannot establish it. Do not invent REST field names
   or infer support from a successful GET or schema validation.
6. Validate captured directives and key-only records against that evidence.
   Report any known dependencies or references that prevent deletion; do not
   claim a generic Payroll Definition LOV is a complete usage check. Respect
   target referential-integrity restrictions. If support or safe identity remains
   unresolved, return actionable blockers without an approval question.
7. If validation passes, identify the group and LDG in the handoff, then show the
   session's standard validation preview and obtain a later contextual approval.
   A delete request or prior create/update approval does not approve this load.
   Approve only the same retained session. Generate the key-only HDL DELETE and
   ZIP in memory, upload and initiate once. Do not retry an uncertain deletion.
8. Return accepted initiation without claiming the record is removed. On a later
   status request, use the standard loader status workflow and its errors. If
   verification is requested, use the declared LDG-scoped exact group lookup;
   absence alone is not proof that an unobserved load succeeded.

Synthetic CSV source when the resolved surrogate ID is confirmed as the key:

```csv
ConsolidationSetId
123456789
```

After approval its DAT representation is:

```text
METADATA|PayrollConsolidationGroup|ConsolidationSetId
DELETE|PayrollConsolidationGroup|123456789
```

This example illustrates serialization; it is not evidence of deletion support
in any target environment. No Comments file or `ClobFiles` entry is needed.

Sources: [Oracle HDL data deletion](https://docs.oracle.com/en/cloud/saas/human-resources/fahdl/data-deletion-using-hcm-data-loader.html),
[supported key types](https://docs.oracle.com/en/cloud/saas/human-resources/fahdl/supported-key-types.html).
