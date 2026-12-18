# Manage Intercompany Period Status FSM CSV Contract

The supplied FSM task ZIP contains `FUN_INTERCO_PERIOD_STATUS.csv` and
`ASM_SETUP_CSV_METADATA.xml`. The XML identifies object type `TASK`, task
`FUN_MANAGE_INTERCOMPANY_PERIOD_STATUS`, and CSV business object
`FUN_INTERCO_PERIOD_STATUS`. The CSV business-object name identifies the FSM
member. The manifest's REST business-object setting is empty.

The supplied CSV contains 37 headers and zero data rows. Use the supplied
file to identify the layout and types. A candidate for import must contain
populated setup records and pass the existing FSM workflow's package checks.

## CSV header order

```text
TrxTypeCode,PeriodName,IntecoCalendar,IntecoPeriodType,PeriodYear,StartDate,EndDate,YearStartDate,QuarterStartDate,Status,PeriodNum,Context,Attribute1,Attribute2,Attribute3,Attribute4,Attribute5,Attribute6,Attribute7,Attribute8,Attribute9,Attribute10,Attribute11,Attribute12,Attribute13,Attribute14,Attribute15,Attribute16,Attribute17,Attribute18,Attribute19,Attribute20,CreatedBy,CreationDate,LastUpdatedBy,LastUpdateDate,LastUpdateLogin
```

Map the XML's `XmlAttributeList` entries to `XmlAttributeTypeList` by position.
Then apply the types by field name. The XML attribute order differs from
the CSV header order. Preserve the CSV header order for the supplied layout.

| Fields | Types in the supplied FSM metadata |
| --- | --- |
| `TrxTypeCode`, `PeriodName`, `IntecoCalendar`, `IntecoPeriodType`, `Status` | String |
| `PeriodYear`, `PeriodNum` | Integer |
| `StartDate`, `EndDate`, `YearStartDate`, `QuarterStartDate` | Date |
| `Context`, `Attribute1` through `Attribute20` | String |
| `CreatedBy`, `LastUpdatedBy`, `LastUpdateLogin` | String |
| `CreationDate`, `LastUpdateDate` | Date-time |

Use calendar, period type, period name, and transaction type together when
reviewing reference scope and possible duplicate or conflicting rows. Verify
the actual import key and duplicate behavior with applicable target evidence.
The supplied header and type metadata leave requiredness, allowed status
codes, accepted date serialization, and update semantics unverified. Preserve
audit and flexfield columns in the layout. Populate them only as supported by
the target contract and existing validation workflow.
