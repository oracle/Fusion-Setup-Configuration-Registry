# Encumbrance Carry Forward Rules Input Validation

These checks apply to rule definitions and their account filters. The target source release is 26.10. The native template and live tests were verified on 27.04, with compatibility through 27.04 confirmed by the developer. The tested native archives were unscoped and used full XML and segment data.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Task and operation | Selected project and target, task code ORA_GL_ENCUMBRANCE_CARRY_FORWARD_RULES, explicit create, update or validation intent, and exact intended rules | Stop the affected preparation | Collect the missing context before selecting or evaluating a package | Every request | |
| Rule identity | Nonblank exact Name and Chart of Accounts selection with its exact StructureInstanceCode | Stop the affected rule | Obtain the requested name and chart or resolve the supplied chart selection | Every parent | resolve_encumbrance_chart |
| Package and current state | Compatible pristine native template and complete current native rule/filter data for identity checks | Stop before preview | Obtain both through the routed shared task export workflow | Create and update preparation | resolve_encumbrance_baseline |
| Parent association | Exact ORA_GL_ENCUMBRANCE_CARRY_FORWARD_RULES.Name matching the intended parent CSV row | Stop the affected filter | Correct the association. FSM resolves the internal parent ID | Every child row | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Native package | Require ORA_GL_ENCUMBRANCE_CARRY_FORWARD_RULES.csv, ORA_GL_ENCUMBRANCE_CARRY_FWD_ACC_RULES.csv and ASM_SETUP_CSV_METADATA.xml in the native archive. The reviewed template has 16 and 107 headers respectively. Match exact header names and order and the native XML object nodes, attribute order and types against the compatible template. Preserve template XML metadata bytes and report incompatible target metadata | Every candidate archive | |
| Scope metadata | The task catalog flags scope availability. In the tested configuration both native business objects showed Scope Enabled = No and the verified template carried no scope values. Preserve the selected target task's native metadata. Hold scoped candidates until the supported scope and its native representation are established | Every candidate archive | |
| Business strings | Name is required with VARCHAR2(30) storage. Description is optional with VARCHAR2(240) storage. Live create preserved the exact 30-character ASCII Name, exact 240-character ASCII Description, and blank Description in separate tests. Verify target length semantics for multibyte input. Live over-limit and multibyte cases remain pending. Preserve exact identity and supplied text without truncation or numeric coercion | Supplied or changed non-DFF business fields | |
| Parent chart context | Parent StructureInstanceCode is a string with documented length 30. KeyFlexfieldCode is length 4. Verify the native GL and GL# context against the resolved chart. The application short-name view width remains unverified. Only the reviewed exact GL application context is used for this task | Every candidate parent | resolve_encumbrance_chart |
| Segment fields | Segment1 through Segment30 positions are native transport columns. Match each populated position to the selected chart's exact deployed physical column and segment assignment. Low and high sizes are VARCHAR2(25) and tree code size is VARCHAR2(30). Do not coerce operands to numbers or populate unrelated segments | Each newly prepared or changed filter | resolve_encumbrance_segments |
| Serialized filter shape | Parse the nonblank FlexFilter XML as data. Require consistent application, key flexfield and structure context between XML and the parent CSV. Use STRING operands on a deployed column. EQUALTO uses one operand matching low and high. BETWEEN uses two exact ordered operands matching low and high. CUSTOM with FND_ACFFF_CONAME equal to IS_LAST_DESCENDENT_OF uses one node matching low and high and a resolved assigned tree. Live create and re-export verified Between and Is Last Descendant Of as separate linked rows containing one condition each. Other operators and multi-condition XML remain pending | Newly prepared or changed account filters | |
| Aggregate consistency | Each supplied LowSegment, HighSegments and TreeSegments projection must agree with the corresponding positions 1–30 and their LF separators, including the final LF. Preserve blank positions. Require the complete native match representation for existing child reconciliation. A waived test returned a corrected low projection on re-export. Apply the exact projection check before every applicable preview | Each prepared child with projections and every child identity check for an update | |
| Descriptive flexfields | Preserve the native headers. Treat AttributeCategory and Attribute1 through Attribute5 on each object as opaque values. Do not check requiredness, length, format, context, eligibility, or defaults. Preserve unchanged update values and any explicitly supplied values without content validation | Both objects | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ECF.VALIDATE_INPUT | step | 10 | validate_input | valid->ECF.DEPENDENCIES;invalid->ECF.DIAGNOSE | none | stop | Check input and native package shape |
