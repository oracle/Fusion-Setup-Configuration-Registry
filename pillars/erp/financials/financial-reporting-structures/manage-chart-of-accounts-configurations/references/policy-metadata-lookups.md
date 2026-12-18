# Conditional policy metadata lookup contract

The base value-set, role and exact-value lookups use REST. No complete public
REST contract for the CoA/segment relationship or account hierarchy/version/parent
was established in the authorized research. These conditional lookups therefore
require verified metadata from a separately selected **SELECT-only Fusion
database route**. The current task action catalog has no database executor;
SVSP.CONTEXT and SVSP.TREE validate supplied evidence locally and do not run SQL. The user must
have authorized that connection for the target; a local worksheet is not proof.
Without a configured upstream route and verified evidence, return a missing dependency for requests needing
these checks. Do not guess an API, bypass the check, or silently omit input context.

The separately authorized upstream executor uses the parameterized SELECT statements below only. It must
validate its database/service identity against the selected Fusion environment,
including agreement with fresh target baseline facts, before consuming results.
Do not hardcode the research tenant, TNS, credentials or sample data in the skill.
Keep credentials outside the repository and internal IDs only in memory. Record
sanitized business-key results, timestamp, resolver and environment binding.
No DML, DDL, PL/SQL execution or package invocation is part of this contract.

## Q1: CoA and segment to value set

Require at least one CoA identifier and one segment identifier before executing.
Supply null for absent alternate identifiers. If both a code and display name
are given, both must match the same row. Deduplicate identical business-key
results and require one distinct combination. Check a supplied ValueSetCode
against the resolved code; never overwrite a disagreement.

```sql
SELECT ci.structure_instance_code,
       ci.name AS chart_of_accounts,
       sg.segment_code,
       sg.name AS segment_name,
       vs.value_set_code
FROM fusion.fnd_kf_str_instances_vl ci
JOIN fusion.fnd_kf_segment_instances si
  ON si.structure_instance_id = ci.structure_instance_id
JOIN fusion.fnd_kf_segments_vl sg
  ON sg.structure_id = ci.structure_id AND sg.segment_code = si.segment_code
JOIN fusion.fnd_vs_value_sets vs ON vs.value_set_id = si.value_set_id
WHERE ci.application_id = 101 AND ci.key_flexfield_code = 'GL#'
  AND (:coa_code IS NULL OR ci.structure_instance_code = :coa_code)
  AND (:coa_name IS NULL OR ci.name = :coa_name)
  AND (:segment_code IS NULL OR sg.segment_code = :segment_code)
  AND (:segment_name IS NULL OR sg.name = :segment_name)
```

## Q2: Exact hierarchy/version within the value set

Require exact supplied tree and version names. Match one distinct version ID.
Keep the ID only long enough to bind Q3. The business output is TreeCode and
TreeVersionName; FSM resolves the internal ID during import.

```sql
SELECT DISTINCT p.tree_structure_code, p.tree_code,
       v.tree_version_id, v.tree_version_name, v.status,
       v.effective_start_date, v.effective_end_date
FROM fusion.fnd_tree_data_source_params p
JOIN fusion.fnd_tree_version_vl v
  ON v.tree_structure_code = p.tree_structure_code
 AND v.tree_code = p.tree_code
WHERE p.tree_structure_code = 'GL_ACCT_FLEX'
  AND p.parameter_value = :value_set_code
  AND p.tree_code = :tree_code
  AND v.tree_version_name = :tree_version_name
```

## Q3: Parent belongs to that exact version

Q2 must pass first. A positive count establishes parent-node membership; it is
not proof of flattening. The separate value REST lookup must identify the From
value as an enabled summary value. Do not substitute another version when absent.

```sql
SELECT COUNT(*) AS matching_parent_nodes
FROM fusion.fnd_tree_node n
WHERE n.tree_structure_code = 'GL_ACCT_FLEX'
  AND n.tree_code = :tree_code
  AND n.tree_version_id = :tree_version_id
  AND n.pk2_start_value = :value_set_code
  AND n.pk1_start_value = :from_value
```

These joins and business keys were checked through SELECT queries against the
authorized 27.04 research target and compared with its FSM export. The lookup
structure also follows the 26.10 import service's TreeCodeVO relationship.
The upstream executor requirement is explicit: this reference is not a portable database
connection implementation and does not make hierarchy validation REST-only.

## Evidence supplied to the local gates

Provide resolver name, retrieval time, exact environment binding, validated DB/
service identity, query-contract version, supplied business-key bindings, match
count and canonical business results. Q1 returns the selected CoA/segment/value
set. Q2/Q3 return tree/version names, status, effective dates and parent membership;
internal IDs remain only in the upstream executor's memory. Tie evidence to the
current request fingerprint and current baseline. Reuse only within that captured
run; changed input, environment or baseline requires fresh evidence. Fail closed
on missing provenance, incomplete pagination, ambiguous identities or stale data.
A user-typed assertion that a tree exists is not verified metadata.
