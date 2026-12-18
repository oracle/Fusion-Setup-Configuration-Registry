# Gig Global Structural Template

This Markdown resource preserves the sanitized structural ZIP and its validation
record for the [Global segment archive contract](ora_gig_global_segment_archive_contract.md).
Use it only at the fallback preparation step selected by the active workflow.
It provides structural evidence, not current target configuration or import approval.

## Restore and validate

1. Read the single `base64` fenced block under **Archive bytes**. Remove only
   whitespace and decode it with strict Base64 validation; never treat this
   Markdown file itself as an import ZIP.
2. Read the single `json` fenced block under **Validation record**. Verify the
   decoded bytes against `template_sha256` before using them. Missing blocks,
   invalid Base64, or a checksum mismatch are `ARTIFACT_PREPARATION` blockers.
3. Verify ZIP integrity, safe unique member paths, member order, exact CSV
   headers/field counts, task/DFF/application identity, parent/selector rows,
   and `template_metadata_sha256` according to the linked archive contract.
4. At the workflow's artifact-preparation step, persist the validated decoded
   ZIP and record only under a new active-project artifact/export path, without
   overwriting files. Bind their paths and checksum to the run. Do not recreate
   an `assets` directory or standalone template files in the skill folder.
5. Construct only the confirmed Global delta, preserving the decoded XML bytes
   and the existing immutable preview/submission approval gates.

The archive and record below replace the standalone ZIP and JSON assets. Keep
them together when maintaining this resource; the archive checksum is unchanged.

## Validation record

```json
{
  "status": "validated",
  "task_code": "ORA_IRC_MANAGE_OM_GIG_DESCRIPTIVE_FLEXFIELDS",
  "dff_code": "IRC_MP_GIGS_DFF",
  "application_id": 821,
  "source_sha256": "be8eaa978306212e0fba593067ec64af19615bcdbcd43786d7181ca1b052b596",
  "template_sha256": "d5178e8d5f4334a97c3a69fc5335b9a2ade0deb7b29776512b732a03b65f0d0b",
  "member_order": [
    "FND_APP_DESCRIPTIVE_FLEXFIELD.csv",
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.csv",
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_SEGMENT.csv",
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT.csv",
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT_VALIDATOR.csv",
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT_LABEL.csv",
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE.csv",
    "ORA_APPLICATION_DESCRIPTIVE_FLEXFIELD_CONTEXT_VALIDATOR.csv",
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_CATEGORY.csv",
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_USAGE.csv",
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE.csv",
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT.csv",
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE_TASK_FLOW.csv",
    "ASM_SETUP_CSV_METADATA.xml"
  ],
  "headers": {
    "FND_APP_DESCRIPTIVE_FLEXFIELD.csv": [
      "DescriptiveFlexfieldCode",
      "ApplicationId",
      "Name",
      "Description",
      "Delimiter",
      "CreationDate",
      "CreatedBy",
      "LastUpdateDate",
      "LastUpdatedBy",
      "LastUpdateLogin"
    ],
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.csv": [
      "FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode",
      "FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId",
      "ContextCode",
      "ContextIdentifier",
      "Name",
      "Description",
      "InstructionHelpText",
      "EnabledFlag",
      "MultirowFlag",
      "AdvancedQueryFlag",
      "TranslatableFlag",
      "CreationDate",
      "CreatedBy",
      "LastUpdateDate",
      "LastUpdatedBy",
      "LastUpdateLogin"
    ],
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_SEGMENT.csv": [
      "FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode",
      "FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId",
      "ContextCode",
      "SegmentCode",
      "SegmentIdentifier",
      "ColumnName",
      "Name",
      "Description",
      "Prompt",
      "ShortPrompt",
      "TerminologyHelpText",
      "InFieldHelpText",
      "DisplayType",
      "DisplayWidth",
      "RequiredFlag",
      "DefaultType",
      "DefaultValue",
      "DerivationValue",
      "ReadOnlyFlag",
      "BIEnabledFlag",
      "BIEqualizationTag",
      "CreationDate",
      "CreatedBy",
      "LastUpdateDate",
      "LastUpdatedBy",
      "LastUpdateLogin",
      "ValueSetCode"
    ],
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT.csv": [
      "FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode",
      "FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId",
      "ContextCode",
      "SegmentCode",
      "SegmentIdentifier",
      "ColumnName",
      "Name",
      "Description",
      "Prompt",
      "ShortPrompt",
      "TerminologyHelpText",
      "InFieldHelpText",
      "SequenceNumber",
      "EnabledFlag",
      "DisplayType",
      "DisplayWidth",
      "DisplayHeight",
      "CheckboxCheckedValue",
      "CheckboxUncheckedValue",
      "RequiredFlag",
      "RangeType",
      "DefaultType",
      "DefaultValue",
      "DefaultValueNumber",
      "DefaultValueDate",
      "DefaultValueTimestamp",
      "DerivationValue",
      "ReadOnlyFlag",
      "BIEnabledFlag",
      "BIEqualizationTag",
      "CreationDate",
      "CreatedBy",
      "LastUpdateDate",
      "LastUpdatedBy",
      "LastUpdateLogin",
      "ValueSetCode",
      "UomClassCode"
    ],
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT_VALIDATOR.csv": [
      "FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode",
      "FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId",
      "ContextCode",
      "ValidatorCode",
      "ValidatorExpression",
      "ErrorMessage",
      "Description",
      "CreatedBy",
      "CreationDate",
      "LastUpdateDate",
      "LastUpdateLogin",
      "LastUpdatedBy"
    ],
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT_LABEL.csv": [
      "FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode",
      "FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId",
      "SegmentLabelCode",
      "Name",
      "Description",
      "BIObjectName",
      "CreationDate",
      "CreatedBy",
      "LastUpdateDate",
      "LastUpdatedBy",
      "LastUpdateLogin"
    ],
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE.csv": [
      "FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode",
      "FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId",
      "FlexfieldUsageCode"
    ],
    "ORA_APPLICATION_DESCRIPTIVE_FLEXFIELD_CONTEXT_VALIDATOR.csv": [
      "FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode",
      "FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId",
      "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode",
      "ValidatorCode",
      "ValidatorExpression",
      "ErrorMessage",
      "Description",
      "CreatedBy",
      "CreationDate",
      "LastUpdateDate",
      "LastUpdateLogin",
      "LastUpdatedBy"
    ],
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_CATEGORY.csv": [
      "FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode",
      "FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId",
      "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode",
      "CategoryCode",
      "CreationDate",
      "CreatedBy",
      "LastUpdateDate",
      "LastUpdatedBy",
      "LastUpdateLogin"
    ],
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_USAGE.csv": [
      "FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode",
      "FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId",
      "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode",
      "FlexfieldUsageCode",
      "ViewPrivilegeName",
      "EditPrivilegeName",
      "CreationDate",
      "CreatedBy",
      "LastUpdateDate",
      "LastUpdatedBy",
      "LastUpdateLogin"
    ],
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE.csv": [
      "FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode",
      "FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId",
      "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE.FlexfieldUsageCode",
      "CategoryCode",
      "PageCode",
      "ProtectedFlag",
      "SequenceNumber",
      "Name",
      "Description",
      "InstructionHelpText",
      "CreationDate",
      "CreatedBy",
      "LastUpdateDate",
      "LastUpdatedBy",
      "LastUpdateLogin"
    ],
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT.csv": [
      "FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode",
      "FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId",
      "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode",
      "SegmentCode",
      "SegmentIdentifier",
      "ColumnName",
      "Name",
      "Description",
      "Prompt",
      "ShortPrompt",
      "TerminologyHelpText",
      "InFieldHelpText",
      "SequenceNumber",
      "EnabledFlag",
      "DisplayType",
      "DisplayWidth",
      "DisplayHeight",
      "CheckboxCheckedValue",
      "CheckboxUncheckedValue",
      "RequiredFlag",
      "RangeType",
      "DefaultType",
      "DefaultValue",
      "DefaultValueNumber",
      "DefaultValueDate",
      "DefaultValueTimestamp",
      "DerivationValue",
      "ReadOnlyFlag",
      "BIEnabledFlag",
      "BIEqualizationTag",
      "IndexedFlag",
      "MultirowUniqueKeyFlag",
      "ShowValueDescription",
      "CreationDate",
      "CreatedBy",
      "LastUpdateDate",
      "LastUpdatedBy",
      "LastUpdateLogin",
      "ValueSetCode",
      "UomClassCode"
    ],
    "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE_TASK_FLOW.csv": [
      "FND_APP_DESCRIPTIVE_FLEXFIELD.DescriptiveFlexfieldCode",
      "FND_APP_DESCRIPTIVE_FLEXFIELD.ApplicationId",
      "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE.FlexfieldUsageCode",
      "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE.CategoryCode",
      "ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE.PageCode",
      "ContextCode",
      "ContextCategoryCode",
      "SequenceNumber",
      "CreationDate",
      "CreatedBy",
      "LastUpdateDate",
      "LastUpdatedBy",
      "LastUpdateLogin"
    ]
  },
  "encoding": "UTF-8",
  "observed_mappings": [
    {
      "ColumnName": "ATTRIBUTE_NUMBER1",
      "DisplayType": "TEXT_BOX"
    },
    {
      "ColumnName": "ATTRIBUTE_DATE1",
      "DisplayType": "DATE_TIME"
    },
    {
      "ColumnName": "ATTRIBUTE_CHAR1",
      "DisplayType": "TEXT_BOX"
    }
  ],
  "template_metadata_sha256": "2b6de68a7b455ce8605d288a43bd807202b71e6baed18bacb1498fb4902f9f7d",
  "sanitization": "Keep root and hidden selector with audit fields cleared; remove all custom rows; clear SubmittedBy and ProcessEnv in XML. All other metadata and CSV headers preserved.",
  "structural_only": true,
  "capture_date": "2026-10-21"
}
```

## Archive bytes

```base64
UEsDBBQAAAAIAAl+VV0nlRxJlAAAANcAAAAhAAAARk5EX0FQUF9ERVNDUklQVElWRV9GTEVYRklF
TEQuY3N2VY7BCsIwDIbvg71DHyAIevI6VzYGm4jiuZQlG4GuLV0RfXu3ig5zypf/g/yS5j6wj/yg
ytBzYDJYOiQovDfc68jONghnPRHIr+vsshueOFKAMlCypI70AcLTC1o9x7vHhVKw4X/YupFtnjXX
UnUXVTf1TcmqguNhDzWPQm71xK8fFIi8vtRGpMMsBhfE4sMO1smzN1BLAwQUAAAACAAJflVdxG+b
+roAAAAnAQAALQAAAE9SQV9GTkRfQVBQX0RFU0NSSVBUSVZFX0ZMRVhGSUVMRF9DT05URVhULmNz
dn2O0W7CMAxF3yfxJ9H+oTSJiFRQYR3irTK1hyIFJ0pdBn9PCdPQXvZ2z72+tu1G91Xb9tp81DvX
dm5vetuYg3Wm0e+axiH7JP5CNtD1y1PAOiIp+2+tSin4AcRHdqjqyEJXKb0f7ZBY/Lwuqw2cSf3e
iawcj5Kn4aFXFFI3jyvDcAyENsBJracgPsfvAhVegAfC7UT5VpwuA48B5FEoRp2pfKJB6AmEy5tq
YJTPhDOV4IV/wyaePC/e7lBLAwQUAAAACAAJflVdYQWLLj8BAABVAgAANQAAAE9SQV9GTkRfQVBQ
X0RFU0NSSVBUSVZFX0ZMRVhGSUVMRF9DT05URVhUX1NFR01FTlQuY3N2lVDLbsIwELwj8Q98gFX1
cek1JDa1lEKUGNqeIhcvwZJjG+Mg0q+vcYAKVapUH9Yzu7O79pB5VidFUWe4SktaMLrCNcnxO6E4
z+4y2K+dtF4egCg4biQokRoBiPzZllir5Jp7aTQVKDXaw9HHvgqaFvQNpiIEGUa7oFRdq+e8BRTD
db3RqHCmtR5VW+P8GTNwrdRGmaZ/AWVZWIKoJqdHXnkm91bxnvUWLvhNCr9FJew66UAQxZuwaMM7
5QfVgFdcdSfi5CF+ZOAlcLHQqo9dU4o1/1TnGYHtOq7kV5SzkEkdRJxxDwMBMe1Rzvd+aUVgsfBD
b4u5aaRGcW0F0bHxiJZp/VrUMzqr6owQ9Pz4cLF3EobxCVZw8vSaPHuMUMJYSadLhus0YXi2KD9+
af7LEcoXK/R0j+YBhhCvcMajb1BLAwQUAAAACAAJflVdzJRvZTEBAABUAgAANAAAAE9SQV9GTkRf
QVBQX0RFU0NSSVBUSVZFX0ZMRVhGSUVMRF9HTE9CQUxfU0VHTUVOVC5jc3Z9UctuwjAQvFfqn1j9
B0hiYSmiEQm0N7TE22RVv3AcRPr1NebRcOllPTP7mLXN1/l+UVX7vKizjagasSv2vCw+uSjK/C3H
ofXkAp2QKzx/ESqZWYmM/9u2cE5RC4GsEZJl1gQ8h9RXY6fRPGEhY6A42sdKNWqzBo0shYe9Nazy
VrvA6t76cMMNek3GKttNK1SuiSZMGH5Z8sFrPI5oWlyP+hAdCgMHhZIr6FhOg1MwNZPDO/4gGfo7
WSF1fWBZj+33wZ7TiXIHasSHuDXtXN5EN/K3+RswHV6n4xeMKszxtX5ObhvOpRzCc01DGocA2kXV
0ym98N0Z5LtRU3Jeivk9IzuOoOgnlTdRyTwmnOYngnI5sRKGsHUyspT4o8/J0nZkWLKt8fqVW6sz
BcNwIa8vv1BLAwQUAAAACAAJflVdztiqAZMAAADvAAAAPgAAAE9SQV9GTkRfQVBQX0RFU0NSSVBU
SVZFX0ZMRVhGSUVMRF9HTE9CQUxfU0VHTUVOVF9WQUxJREFUT1IuY3N2fY3LCgIxDEX3gn9S/Iex
DyhUGXwM7oYyjUOgTEsbpP69QUHUhbucm5wbs1dj1/ej0kd5sP3JDno0Tl+M1U5tFNSpYCa8gYnQ
rggxyBRAmL9al3PEyROmxQYh00LQ6OkNPmLwlMo36ZYL1Mr3QpeSyo7BzyDe/3khC3iCsL2/Jo4U
s3C+0jlzC/ygSzMuH8zmevUAUEsDBBQAAAAIAAl+VV3HhTCEiAAAANcAAAAzAAAAT1JBX0ZORF9B
UFBfREVTQ1JJUFRJVkVfRkxFWEZJRUxEX1NFR01FTlRfTEFCRUwuY3N2fYzdCsIgGEDvg95EeofN
HxBkyVbRnTj9GoZT2T6i3r6QKLrp8nA4R3TMNFobxgfaS32QJ26E4mchuWI7BqtbQsFwAxHhfgkQ
Pc0eiPibNaXE4CyGnKQnA0wzJFR2hFjjzs5APuucSCv34xUcVkEXqCWz+Abw7YMou+Kx+BdV8cVf
qfIU0nbzBFBLAwQUAAAACAAJflVdN7UVelUAAAB3AAAAKwAAAE9SQV9GTkRfQVBQX0RFU0NSSVBU
SVZFX0ZMRVhGSUVMRF9VU0FHRS5jc3Zz83OJdwwIiHdxDXYO8gwI8QxzjXfzcY1w83T1cdFzSS1O
LsosKMksS3XLSa1Iy0zNSXHOT0nVccOrzbGgICczObEkMz/PM0UHrjO0ODE9FaSdlwsAUEsDBBQA
AAAIAAl+VV0pzBrFoQAAABkBAAA7AAAAT1JBX0FQUExJQ0FUSU9OX0RFU0NSSVBUSVZFX0ZMRVhG
SUVMRF9DT05URVhUX1ZBTElEQVRPUi5jc3Z9js0KwjAQhO+CbxL6DjU/EIhtqbX0FkKzlkBoQrJI
fXuDgqiH3vab3ZlZ0TBdd51m/EJ72Q1y5FooPgnJFasY5Dm5iO4OwsN2c+AtDRaI2LXVMXo3G3Rh
lZa0fa137zVtm4FPQ0XDirDhq2E03lmDIf0S32KCnEsy4SmFdC5gFiCfT8uCJjAI9vR4T0VihYky
Ga+xpMAfqrC49YuL83h4AlBLAwQUAAAACAAJflVdcKPkOogAAADrAAAANgAAAE9SQV9GTkRfQVBQ
X0RFU0NSSVBUSVZFX0ZMRVhGSUVMRF9DT05URVhUX0NBVEVHT1JZLmNzdn2N3QqDIBiGzwe7E+ke
nD8gSEW50ZlIfgtBVExG3f3CDsZOOnzeX95SjfteUzaSQfRKvJjmkk1cMEkbCuucXSruA9zD9nbg
LYkWEL+s4ZS8m01xMQiLugHry7wmXavYpBoSQ4Gt1AdiCiwx7ydkqGv0EE8A+9iRNGt5JntQNX74
b8q4uHC/fQFQSwMEFAAAAAgACX5VXXhKAleaAAAAFQEAADMAAABPUkFfRk5EX0FQUF9ERVNDUklQ
VElWRV9GTEVYRklFTERfQ09OVEVYVF9VU0FHRS5jc3Z9jUsKgzAUReeF7iS4B5sPBIIGq+IsBPMq
D1ITNFi7+xbbUpw4PPfDEQUzudaG8SutpK5ly41QvBOSK5YxmPsJY8IFhIf1huAdDQ6IOLzlMXrs
bcIwSkfKKjeHe0PLouZdndEwJljTx/DzNbMdYItahIeecEEPAxT2DoQ7TPuETrB5mU1fAHd5EmXn
1ET3pq34475UYcDxfHoBUEsDBBQAAAAIAAl+VV2mNPdxuQAAADsBAAAqAAAAT1JBX0ZORF9BUFBf
REVTQ1JJUFRJVkVfRkxFWEZJRUxEX1BBR0UuY3N2fY7RjsIgFETfN/FPiP9QC7gkTSXWbvaNIMw2
JBSQ0o3+/WrNanzx7Z47c+8Mb6mqpFSUdfVeyIP4Yoo37JsL1tA1xWSyS8X9gnucfxy8raMF4W/P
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
LQAAAAAAAAAAAAAAgAHTAAAAT1JBX0ZORF9BUFBfREVTQ1JJUFRJVkVfRkxFWEZJRUxEX0NPTlRF
WFQuY3N2UEsBAhQDFAAAAAgACX5VXWEFiy4/AQAAVQIAADUAAAAAAAAAAAAAAIAB2AEAAE9SQV9G
TkRfQVBQX0RFU0NSSVBUSVZFX0ZMRVhGSUVMRF9DT05URVhUX1NFR01FTlQuY3N2UEsBAhQDFAAA
AAgACX5VXcyUb2UxAQAAVAIAADQAAAAAAAAAAAAAAIABagMAAE9SQV9GTkRfQVBQX0RFU0NSSVBU
SVZFX0ZMRVhGSUVMRF9HTE9CQUxfU0VHTUVOVC5jc3ZQSwECFAMUAAAACAAJflVdztiqAZMAAADv
AAAAPgAAAAAAAAAAAAAAgAHtBAAAT1JBX0ZORF9BUFBfREVTQ1JJUFRJVkVfRkxFWEZJRUxEX0dM
T0JBTF9TRUdNRU5UX1ZBTElEQVRPUi5jc3ZQSwECFAMUAAAACAAJflVdx4UwhIgAAADXAAAAMwAA
AAAAAAAAAAAAgAHcBQAAT1JBX0ZORF9BUFBfREVTQ1JJUFRJVkVfRkxFWEZJRUxEX1NFR01FTlRf
TEFCRUwuY3N2UEsBAhQDFAAAAAgACX5VXTe1FXpVAAAAdwAAACsAAAAAAAAAAAAAAIABtQYAAE9S
QV9GTkRfQVBQX0RFU0NSSVBUSVZFX0ZMRVhGSUVMRF9VU0FHRS5jc3ZQSwECFAMUAAAACAAJflVd
KcwaxaEAAAAZAQAAOwAAAAAAAAAAAAAAgAFTBwAAT1JBX0FQUExJQ0FUSU9OX0RFU0NSSVBUSVZF
X0ZMRVhGSUVMRF9DT05URVhUX1ZBTElEQVRPUi5jc3ZQSwECFAMUAAAACAAJflVdcKPkOogAAADr
AAAANgAAAAAAAAAAAAAAgAFNCAAAT1JBX0ZORF9BUFBfREVTQ1JJUFRJVkVfRkxFWEZJRUxEX0NP
TlRFWFRfQ0FURUdPUlkuY3N2UEsBAhQDFAAAAAgACX5VXXhKAleaAAAAFQEAADMAAAAAAAAAAAAA
AIABKQkAAE9SQV9GTkRfQVBQX0RFU0NSSVBUSVZFX0ZMRVhGSUVMRF9DT05URVhUX1VTQUdFLmNz
dlBLAQIUAxQAAAAIAAl+VV2mNPdxuQAAADsBAAAqAAAAAAAAAAAAAACAARQKAABPUkFfRk5EX0FQ
UF9ERVNDUklQVElWRV9GTEVYRklFTERfUEFHRS5jc3ZQSwECFAMUAAAACAAJflVdV2sFfVoBAAC1
AgAALQAAAAAAAAAAAAAAgAEVCwAAT1JBX0ZORF9BUFBfREVTQ1JJUFRJVkVfRkxFWEZJRUxEX1NF
R01FTlQuY3N2UEsBAhQDFAAAAAgACX5VXa8Y9rmpAAAAdgEAADQAAAAAAAAAAAAAAIABugwAAE9S
QV9GTkRfQVBQX0RFU0NSSVBUSVZFX0ZMRVhGSUVMRF9QQUdFX1RBU0tfRkxPVy5jc3ZQSwECFAMU
AAAACAAJflVdIWggOwgHAADMQQAAGgAAAAAAAAAAAAAAgAG1DQAAQVNNX1NFVFVQX0NTVl9NRVRB
REFUQS54bWxQSwUGAAAAAA4ADgAgBQAA9RQAAAAA
```
