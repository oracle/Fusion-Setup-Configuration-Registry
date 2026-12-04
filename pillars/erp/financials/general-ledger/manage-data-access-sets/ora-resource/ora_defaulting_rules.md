# Manage Data Access Sets Defaulting Rules

Authoring source: the derived Manage Data Access Sets FSCR resource analysis workbook, Defaults!A5:E29 and ImportFields!A5:F87.

## Standard Defaults

Each CSV field is qualified by its file name. These rules include direct-value propagation and verified derivations as well as defaults. A required direct value cannot be replaced by an invented default. Use only resolver outputs whose applicable checks passed; a blank resolver indicates the explicit source-backed literal, supplied field or parent-field transformation shown here. No rule may alter bytes already captured by Data Loader.

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Operation | create only for an explicit setup request; otherwise retain requested validate | Operation omitted in a setup request | No |  |
| Mode | explicit | No explicit request for a ledger implicit set | No |  |
| GL_ACCESS_SET_DEF.csv:Name | Exact user DAS name; implicit uses exact ledger name; ledger resolver applies only to implicit naming | New parent | No; reject contradictory supplied values | resolve_ledgers |
| GL_ACCESS_SET_DEF.csv:SecuritySegmentCode | F full ledger, B primary balancing, M management; implicit F | New parent | No; reject contradictory supplied values |  |
| GL_ACCESS_SET_DEF.csv:EnabledFlag | Y unless explicit create input says N; implicit Y | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:PeriodSetName | Internal calendar name from ledger tuple + calendar LOV | New parent | No; reject contradictory supplied values | resolve_coa_calendar |
| GL_ACCESS_SET_DEF.csv:AutomaticallyCreatedFlag | N explicit; Y only explicit implicit-for-ledger intent | New parent | No; reject contradictory supplied values |  |
| GL_ACCESS_SET_DEF.csv:LastUpdatedBy | Leave empty on create | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:LastUpdateDate | Leave empty on create | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:LastUpdateLogin | Leave empty on create | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:CreatedBy | Leave empty on create | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:CreationDate | Leave empty on create | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:Description | User description or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:Attribute1 | Validated target DFF value or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:Attribute2 | Validated target DFF value or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:Attribute3 | Validated target DFF value or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:Attribute4 | Validated target DFF value or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:Attribute5 | Validated target DFF value or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:Attribute6 | Validated target DFF value or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:Attribute7 | Validated target DFF value or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:Attribute8 | Validated target DFF value or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:Attribute9 | Validated target DFF value or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:Attribute10 | Validated target DFF value or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:Attribute11 | Validated target DFF value or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:Attribute12 | Validated target DFF value or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:Attribute13 | Validated target DFF value or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:Attribute14 | Validated target DFF value or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:Attribute15 | Validated target DFF value or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:AttributeCategory | Validated DFF context or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:DefaultLedgerName | Exact selected default ledger name, or empty; implicit target ledger; never choose the first assignment as an explicit default | New parent | No; fill only when omitted or apply documented server-owned blank | resolve_ledgers |
| GL_ACCESS_SET_DEF.csv:StructureInstanceNumber | chartOfAccountsLOV.StructureInstanceNumber = ledgersLOV.ChartOfAccountsId | New parent | No; reject contradictory supplied values | resolve_coa_calendar |
| GL_ACCESS_SET_DEF.csv:StructureInstanceCode | chartOfAccountsLOV.StructureInstanceCode | New parent | No; reject contradictory supplied values | resolve_coa_calendar |
| GL_ACCESS_SET_DEF.csv:KeyFlexfieldCode | GL# | New parent | No; reject contradictory supplied values |  |
| GL_ACCESS_SET_DEF.csv:SecuredSegValueSetCode | B: BalSegValueSetCode; M: MgtSegValueSetCode; F: empty | New parent | No; reject contradictory supplied values | resolve_segment_context |
| GL_ACCESS_SET_DEF.csv:ApplicationShortName | GL | New parent | No; reject contradictory supplied values |  |
| GL_ACCESS_SET_DEF.csv:Description1 | Empty unless exact value-set description is needed for disambiguation | New parent | No; fill only when omitted or apply documented server-owned blank | resolve_segment_context |
| GL_ACCESS_SET_DEF.csv:Name1 | Exact selected default ledger name, or empty; implicit target ledger; never choose the first assignment as an explicit default | New parent | No; fill only when omitted or apply documented server-owned blank | resolve_ledgers |
| GL_ACCESS_SET_DEF.csv:UserPeriodSetName | accountingCalendarsLOV.UserPeriodSetName or exact matching ledger CSV alias | New parent | No; reject contradictory supplied values | resolve_coa_calendar |
| GL_ACCESS_SET_DEF.csv:AttributeDate1 | Validated target DFF dateTime or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:AttributeDate2 | Validated target DFF dateTime or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:AttributeDate3 | Validated target DFF dateTime or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:AttributeDate4 | Validated target DFF dateTime or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:AttributeDate5 | Validated target DFF dateTime or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:AttributeNumber1 | Validated target DFF decimal or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:AttributeNumber2 | Validated target DFF decimal or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:AttributeNumber3 | Validated target DFF decimal or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:AttributeNumber4 | Validated target DFF decimal or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| GL_ACCESS_SET_DEF.csv:AttributeNumber5 | Validated target DFF decimal or empty | New parent | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:GL_ACCESS_SET_DEF.Name | Exact generated parent Name | New explicit assignment | No; reject contradictory supplied values |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:Name | Exact assigned ledger or ledger-set Name | New explicit assignment | No; reject contradictory supplied values | resolve_ledgers |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:AllSegmentValueFlag | Y for full ledger/all values; N for restricted | New explicit assignment | No; reject contradictory supplied values |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:AccessPrivilegeCode | R Read Only or B Read and Write; no default privilege | New explicit assignment | No; reject contradictory supplied values |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:SegmentValue | Exact single value or parent node; empty for all values | New explicit assignment | No; reject contradictory supplied values | verify_segment_values |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:TreeCode | Associated tree code for parent; otherwise empty; retain verified tree aliases consistently | New explicit assignment | No; reject contradictory supplied values | resolve_segment_context |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:TreeVersionName | Exact verified version display name for parent; otherwise empty; retain verified tree aliases consistently | New explicit assignment | No; reject contradictory supplied values | resolve_segment_context |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:LastUpdateDate | Leave empty on create | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:LastUpdatedBy | Leave empty on create | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:LastUpdateLogin | Leave empty on create | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:CreationDate | Leave empty on create | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:CreatedBy | Leave empty on create | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:StartDate | Validated ISO YYYY-MM-DD or empty | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:EndDate | Validated ISO YYYY-MM-DD or empty | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:StatusCode | I only for a new explicit assignment; never carry deletion status D from an export | New explicit assignment | No; reject contradictory supplied values |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:Attribute1 | Validated target DFF value or empty | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:Attribute2 | Validated target DFF value or empty | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:Attribute3 | Validated target DFF value or empty | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:Attribute4 | Validated target DFF value or empty | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:Attribute5 | Validated target DFF value or empty | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:Attribute6 | Validated target DFF value or empty | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:Attribute7 | Validated target DFF value or empty | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:Attribute8 | Validated target DFF value or empty | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:Attribute9 | Validated target DFF value or empty | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:Attribute10 | Validated target DFF value or empty | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:Attribute11 | Validated target DFF value or empty | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:Attribute12 | Validated target DFF value or empty | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:Attribute13 | Validated target DFF value or empty | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:Attribute14 | Validated target DFF value or empty | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:Attribute15 | Validated target DFF value or empty | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:SegmentValueTypeCode | S for all/single; C for parent | New explicit assignment | No; reject contradictory supplied values |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:ChartOfAccountStructIdTrans | Parent StructureInstanceNumber | New explicit assignment | No; reject contradictory supplied values | resolve_coa_calendar |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:PeriodSetNameTrans | Parent internal PeriodSetName | New explicit assignment | No; reject contradictory supplied values | resolve_coa_calendar |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:AccountedPeriodTypeTrans | Verified ledger AccountedPeriodType = calendar PeriodType | New explicit assignment | No; reject contradictory supplied values | resolve_coa_calendar |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:BooleanAllSegmentValueTrans | Literal true for Y; false for N; serialize lowercase true/false | New explicit assignment | No; reject contradictory supplied values |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:AttributeCategory | Validated DFF context or empty | New explicit assignment | No; fill only when omitted or apply documented server-owned blank |  |
| ORA_GL_ACCESS_SET_ASSIGNMENT_DEF.csv:TreeCode1 | Same verified code as TreeCode for parent; otherwise empty; retain verified tree aliases consistently | New explicit assignment | No; reject contradictory supplied values | resolve_segment_context |
| Implicit child CSV | Header only; no manual assignment rows | Implicit-for-ledger definition creation | No |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DAS.DEFAULTS | decision | 40 | apply_default | pass->DAS.DESIGN;blocked->DAS.RETURN_ISSUES | DAS.LOOKUPS | stop | All applicable identities and metadata resolved |
