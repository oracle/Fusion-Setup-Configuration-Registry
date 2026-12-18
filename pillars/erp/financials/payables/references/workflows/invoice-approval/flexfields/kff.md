# AP account segments and enterprise setup

AP Invoice Approval consumes the General Ledger Accounting Flexfield (`GL#`, application `101`). It does not define a separate invoice account KFF. A cost center, company or natural account is meaningful only within the customer's ledger, chart-of-accounts structure/instance and value set.

Retrieve the setup through existing FSCR owning skills:

| Needed for policy interpretation | Existing FSCR route | Metadata to retain |
| --- | --- | --- |
| Invoice business unit and financial context | `pillars/erp/financials/organization-structures/ora-resource/ora_reference_lookups.md` | Exact `BusinessUnitId`, `BusinessUnitName`, `PrimaryLedgerId`, `LegalEntityId`, `ActiveFlag`; the declared read is `finBusinessUnitsLOV`. |
| Ledger and accounting context | `general-ledger/manage-primary-ledgers/SKILL.md`; organization-structures declared `ledgersLOV` lookup | Ledger identity and verified currency/COA association from the supported owning contract. The LOV identity lookup alone does not prove every ledger setting. |
| COA identity | `financial-reporting-structures/manage-chart-of-accounts-structure-instances/ora-resource/ora_reference_lookups.md` | Exact `chartOfAccountsLOV` match; retain `Name`, `StructureInstanceId`, `StructureInstanceCode`, `StructureInstanceNumber`, `EnabledFlag`. |
| COA segments, labels and assigned value sets | `financial-reporting-structures/manage-chart-of-accounts-structures/` and `manage-chart-of-accounts-structure-instances/` | Current structure/instance, segment sequence/storage position, business label/qualifier, assigned value set and enabled state. Use each owning task's supported retrieval/export route; an identity LOV is insufficient for segment definitions. |
| Value-set definition and valid values | `core/fusion-api/apps-common/value-sets/` read-only contract | Value-set identity, validation/dependency context, stored values, descriptions and effective/enabled status. This is a read, not the GL value creation/update workflow. |
| Full account combination | `financial-reporting-structures/manage-account-combinations/` and the owning supported read contract | Combination identity, component values and COA context. Its COA identity lookup alone does not retrieve existing combinations. |

The named paths are relative to `pillars/erp/financials/` except those beginning with `core/`. Live reads use `core/fusion-api/rest-api-client/`. For setup tasks that permit current-data export, delegate to `shared/setup-export/task-level-export/` with the exact task and both support flags. Follow the owning skill's retrieval restrictions; never substitute a full export where the owner permits only scoped reads or templates.

The existing value-set read contract includes `/fscmRestApi/resources/11.13.18.05/valueSets`, its `validationTable` child and its `values` child. Use response identifiers, complete paging and exact contextual matches. A table-validated set may require the owning object's lookup; do not assume every valid value is returned as an independent-values list.

Map the discovered segment to the correct invoice-line/distribution SRC attribute. `accountSegment`, `costCenterSegment` and numbered combination segments are not interchangeable. Do not assume Cost Center is Segment2, split an account string by a guessed delimiter or derive an approver from the segment description. Preserve stored codes, including leading zeros, separately from names. A manager policy also needs an authoritative effective manager/user mapping.
