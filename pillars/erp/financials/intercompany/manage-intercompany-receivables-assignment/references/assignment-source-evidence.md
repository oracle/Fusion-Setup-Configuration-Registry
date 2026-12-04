# Assignment evidence and Organizations comparison

Reviewed 2026-11-17 using ADE Code Search and numbered source reads. This file
records derived contracts, not source-code copies or tenant setup values.

## What the Organizations skill contributes

| Pattern reviewed | Assignment application |
|---|---|
| Current populated same-task export for existing-record comparison | Use an authorized current assignment export with complete target/scope provenance; never use an Organizations export as assignment evidence |
| Shape, UI and FSM behavior are separate contracts | Apply assignment table/entity facts below without treating them as proof of CSV clear/default encoding |
| Retain omitted update values and compare business differences | Preserve the complete assignment baseline; a create collision requires explicit update intent |
| Native import checks disclosed before unchanged Core approval | The developer separately authorized the same policy for assignments on 2026-11-17: delegate remaining native eligibility with pending-check notices before Core approval. Retained assignment checks still block on failure |
| Fail closed when a retained lookup fails | No first-match selection, unknown-as-absent decision, fabricated technical input or endpoint fallback |

## Assignment-specific source facts

Source series: FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64, central read-only label
261116.1801.S. This rolling development snapshot is not proof of the selected
target's deployed build. Use compatible target evidence before execution.
Paths below are relative to fusionapps/fin/components/ledger/fun/intercompanySetup/
unless otherwise stated. No live Fusion validation or import was performed.

| Source | Numbered coverage inspected | SHA-256 | Derived fact |
|---|---|---|---|
| dbSchema/database/fusionDB/FUSION/fun_trx_type_ar_maps.table | Column declarations and indexes, 67-770 and 958-1051 | 32b1651aa050f78d31b1069834e386d36517a51320fbd1ed1efcce7ee69509e6 | TRX_TYPE_MAP_ID primary identity; unique TRX_TYPE_ID/BU_ID pair; assignment-specific column shapes |
| model/src/oracle/apps/financials/commonModules/intercompanySetup/model/entity/TransactionTypeMapEO.xml | View accessors, attributes, alternate key and validators, 23-307, 630-678, 875-942 | 8e47d11d07245860d4a22a7a589cdc9be89870d2adac83784cdb3b587664d928 | BU/type alternate key and duplicate validation; global generated identity; reference validators; stored flag and transient UI boolean |
| model/src/oracle/apps/financials/commonModules/intercompanySetup/model/entity/TransactionTypeMapEOImpl.java | 185-271 and 949-1001 | 287cf95cb4ef0f2bbc9f307552cd3ca59d9c0b3b57cd193798859c3ae475a23c | UI boolean maps true/false to Y/N and null reads false; standard-credit Y requires a negative credit-memo type; invoice/memo validation delegates to scoped native views |
| model/src/oracle/apps/financials/commonModules/intercompanySetup/transactionTypeMapService/view/TransactionTypeMapVO.xml | 8-65, 176-227, 333-451 and 453-535 | 136b8b81e6bc378ed8ff378956e3daa91a41892bfe9d8025ade0988ab1c794a0 | Exported names and independent set codes; NegRecTxnType is a name expression for stored AR_CM_TRX_TYPE_ID; alternate key delegates to entity key |
| model/src/oracle/apps/financials/commonModules/intercompanySetup/transactionTypeMapService/applicationModule/TransactionTypeMapServiceAMImpl.java | 168-260 and 263-556 | 6d6ef382a34081ff7300a05ebee2fb7c132b3068a7f1bfa54513e62ea3529e6e | Native migration resolves type code, enterprise-scoped BU name, independent AR name/set pairs and negative type name; then remaps primary keys using AltKey before readXML |
| model/src/oracle/apps/financials/commonModules/intercompanySetup/model/view/ArCmTrxTypeValidateVVO.xml | 19-64 and 184-264 | 165d5d46022b431bfaabed62ae76b6735b83e5060827875fa14586b4c2bb6261 | Invoice/credit types require class INV/CM, creation sign A and effective dates; eligible set is the BU's AR_TRANSACTION_TYPE assignment or Common set 0 |
| model/src/oracle/apps/financials/commonModules/intercompanySetup/model/view/ArMemoLineVVO.xml | 23-100 | 41120ca865b0987c3d21a56a75958bcf37fa37da5f0c219c4615528301f712eb | Memo-line reference group is AR_MEMO_LINES and scoped values have effective-date checks |
| model/src/oracle/apps/financials/commonModules/intercompanySetup/model/view/TransactionTypeVVO.xml | 62-102 and 268-348 | dfdf0222feb07cd7685bfc90e0224760ca2b967b397330699b7f42d59f92e893 | Native enabled-type selection requires EnabledFlag Y; flag meaning is distinct from invoicing applicability |
| fin/fun/db/data/FinFunShared/SetupBusinessObjectSD.xml, relative to fusionapps/ | 19791-19815 | 3be1ecd55a55957e19aeaba2ae030ba0a1f1806e6a2aead0ee4dcb990d2ec17f | FUN_TRX_TYPE_AR_MAPPING registers TransactionTypeMapService with native FUN_TRANSACTION_TYPE_MAP.xml and the observed row node |

## Identity, import and reference boundaries

- Match existing records by exact resolved Intercompany type and BU identities.
  CSV-facing TrxTypeCode/BuName are the natural-reference inputs. Neither AR
  transaction type nor memo line distinguishes two records with the same key.
- The native migration service remaps the alternate key before reading native
  XML. This supports existing-record matching, but does not prove every CSV
  adapter's create/update, omission, clearing or concurrency behavior. Preserve
  the FSM route and observed CSV metadata; never submit the native XML directly.
- NegRecTxnType is a credit-memo type name. Native import first searches the
  BU's AR_TRANSACTION_TYPE set, then Common set 0 if no eligible name is found.
  It checks CM class and effective dates; native entity validation additionally
  checks creation sign A. Do not assume the negative type shares RaCustSetCode.
- Native negative-name SQL construction at service lines 392 and 399 does not
  show parameter binding or escaping. Preparation therefore rejects names with
  a single quote or control character on this route; do not invent escaping,
  alter the reference name or treat this safety boundary as delegated eligibility.
- A REST finder hit proves only its documented coverage. The explicit
  2026-11-17 developer decision delegates remaining native eligibility,
  including current dates and creation-sign checks, to native import with
  pending-check notices. No unsupported SQL or private VO endpoint is added.
- Table memo fields are nullable and validateMemoLine accepts null, while the
  service VO uses inner joins to AR references. Do not infer that an export
  exposes orphaned/unsupported rows or that blank CSV fields clear a memo line.
  Baseline absence needs demonstrated completeness for the requested key/scope.
- Explicit standard/on-account choices use source-verified assignment Y/N in
  the observed string field, with final native CSV acceptance still pending.
  This is not permission to invent clear tokens. Preserve observed blank
  distinctly from omission; explicit CSV clearing remains unsupported.

## Public documentation supporting read contracts

The latest accessible Financials and Common Features REST guides verified on
2026-11-17 were 26D; 27A guide roots were unavailable.

- [Financials business units](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-finbusinessunitslov-get.html): the Organizations comparison identifies this general BU identity resource. It exposes BusinessUnitId, BusinessUnitName, LegalEntityId, ActiveFlag and PrimaryLedgerId; KeywordFinder accepts SearchTerm and q supports BusinessUnitId. Use complete candidate retrieval, exact full-name matching and numeric-ID verification under Financial BU Identity in ora_reference_lookups.md. Assignment's native enterprise-scoped name mapping supports this identity boundary; do not copy Organizations' LE-equality rule or treat general BU identity as proof of Receivables eligibility. Reverified through the 26D REST index on 2026-11-17; 27A remained unavailable.
- [BU set assignments](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-setidassignmentsbusinessunit-get.html): AssignmentFinder takes DeterminantValue and ReferenceGroupName; response includes DeterminantType, DeterminantValue, ReferenceGroupName, SetId, SetCode and OrganizationId.
- [AR reference contracts](ar-reference-rest-contract.md): type, memo-line and set-code/name lookup sources.

Documentation establishes resource contracts; this source review establishes
assignment-specific mappings. Neither is a live target validation receipt.
