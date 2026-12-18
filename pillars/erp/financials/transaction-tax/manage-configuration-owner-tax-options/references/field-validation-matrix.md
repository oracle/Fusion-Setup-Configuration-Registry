# Complete field validation matrix

Source: process-bound CSV Template Report; all 56 fields are retained. Required is the template marker, not a request to populate audit columns. Create ownership follows native-create-contract.md. Update ownership follows native-update-contract.md and field-contract.json; field presence alone does not establish writability.

| Position | Field | UI/report label | Type | Length | Required | Alternate key | Role |
|---|---|---|---|---|---|---|---|
| 1 | ApplicationId | ApplicationId | int |  | Y | Y | identity |
| 2 | EntityCode | EntityCode | string | 30 | Y | Y | identity |
| 3 | EventClassCode | Event Class | string | 30 | Y | Y | identity |
| 4 | EffectiveFrom | Start Date | date |  | Y | Y | identity |
| 5 | EnabledFlag | Enabled | string | 1 | Y | Y | identity |
| 6 | IndirectTaxOrWhtFlag | IndirectTaxOrWhtFlag | string | 1 | N | Y | identity |
| 7 | PartyTypeCode | PartyTypeCode | string | 30 | Y | Y | identity |
| 8 | PartyName | PartyName | string | 240 | N | Y | identity |
| 9 | AllowExemptionsFlag | Allow exemptions | string | 1 | N | N | business option |
| 10 | AllowManualLinRecalcFlag | Allow recalculation of manual tax lines | string | 1 | Y | N | business option |
| 11 | AllowManualLinesFlag | Allow entry of manual tax lines | string | 1 | Y | N | business option |
| 12 | AllowOffsetTaxCalcFlag | Allow offset tax calculation | string | 1 | Y | N | business option |
| 13 | AllowOverrideFlag | Allow override of calculated tax lines | string | 1 | Y | N | business option |
| 14 | CreatedBy | CreatedBy | string | 64 | Y | N | system-managed audit |
| 15 | CreationDate | CreationDate | dateTime |  | Y | N | system-managed audit |
| 16 | CtrlEffOvrdCalcLinesFlag | Tax line override impacts other tax lines | string | 1 | Y | N | business option |
| 17 | DefIntrcmpTrxBizCategory | DefIntrcmpTrxBizCategory | string | 240 | N | N | business option |
| 18 | DefaultRoundingLevelCode | Rounding Level | string | 30 | Y | N | business option |
| 19 | DetFactorTemplCode | Regime Determination Set | string | 30 | Y | N | business option |
| 20 | EffectiveTo | End Date | date |  | N | N | business option |
| 21 | EnforceTaxFromAcctFlag | Enforce tax from account | string | 1 | Y | N | business option |
| 22 | EnforceTaxFromRefDocFlag | Enforce tax from reference document | string | 1 | Y | N | business option |
| 23 | EnterOvrdInclTaxLinesFlag | Allow override and entry of inclusive tax lines | string | 1 | Y | N | business option |
| 24 | ExmptnPtyBasisHier1Code | Exemptions Party Basis 1 | string | 30 | N | N | business option |
| 25 | ExmptnPtyBasisHier2Code | Exemptions Party Basis 2 | string | 30 | N | N | business option |
| 26 | LastUpdateDate | LastUpdateDate | dateTime |  | Y | N | system-managed audit |
| 27 | LastUpdateLogin | LastUpdateLogin | string | 32 | N | N | system-managed audit |
| 28 | LastUpdatedBy | LastUpdatedBy | string | 64 | Y | N | system-managed audit |
| 29 | OffsetTaxBasisCode | Offset Tax Basis | string | 30 | N | N | business option |
| 30 | PerfAddnlApplForImprtFlag | Perform additional applicability for imported documents | string | 1 | Y | N | business option |
| 31 | ProcessForApplicabilityFlag | Allow tax applicability | string | 1 | Y | N | business option |
| 32 | RecordTypeCode | RecordTypeCode | string | 30 | Y | N | business option |
| 33 | RoundingLevelHier1Code | Rounding Precedence 1 | string | 30 | N | N | business option |
| 34 | RoundingLevelHier2Code | Rounding Precedence 2 | string | 30 | N | N | business option |
| 35 | RoundingLevelHier3Code | Rounding Precedence 3 | string | 30 | N | N | business option |
| 36 | RoundingLevelHier4Code | Rounding Precedence 4 | string | 30 | N | N | business option |
| 37 | TaxTolAmtRange | Tolerance Range Amount | decimal |  | N | N | business option |
| 38 | TaxTolerance | Tolerance Percentage | int |  | N | N | business option |
| 39 | ApplicationShortName | ApplicationShortName | string | 50 | N | N | derived reference |
| 40 | ApplicationId1 | ApplicationId1 | long |  | N | N | derived reference |
| 41 | AllowTaxParamExtnFlag | AllowTaxParamExtnFlag | string | 1 | N | N | business option |
| 42 | AllowUserApiExtnFlag | AllowUserApiExtnFlag | string | 1 | N | N | business option |
| 43 | DefTaxPointBasis | Default Tax Point Basis | string | 30 | N | N | business option |
| 44 | TaxVarianceCalcFlag | Allow supplier tax variance calculation | string | 1 | N | N | business option |
| 45 | AllowRecCnsgnRcptFlag | AllowRecCnsgnRcptFlag | string | 1 | N | N | business option |
| 46 | WhtCalcPointFlag | WhtCalcPointFlag | string | 1 | N | N | business option |
| 47 | TaxAuthInvCreationPoint | TaxAuthInvCreationPoint | string | 30 | N | N | business option |
| 48 | WhtCashDiscountApplFlag | WhtCashDiscountApplFlag | string | 1 | N | N | business option |
| 49 | TrxTaxWhtApplicabilityFlag | TrxTaxWhtApplicabilityFlag | string | 1 | N | N | business option |
| 50 | AcctRepTreatmentCode | Create accounting | string | 30 | N | N | business option |
| 51 | InclusiveTreatmentCode | Inclusive Treatment for Calculated Tax | string | 30 | N | N | business option |
| 52 | CalcVarianceFlag | CalcVarianceFlag | string | 80 | N | N | business option |
| 53 | EnableInclTaxCalcFlag | Inclusive Treatment for Calculated Tax | string | 1 | N | N | business option |
| 54 | SrvcPrvdrName | SrvcPrvdrName | string | 360 | N | N | derived reference |
| 55 | ServiceProviderName | ServiceProviderName | string | 4000 | N | N | derived reference |
| 56 | UseRoundedAmtForConvFlag | UseRoundedAmtForConvFlag | string | 1 | N | N | business option |

## Verified service/entity mapping

Source release 11.13.27.01.0. Service exposure is not sufficient proof of successful FSM create serialization. See [native rules](native-source-rules.md) for active validations and ownership boundaries.

| CSV field | Verified role | Entity required | Entity default | UI-only default |
|---|---|---|---|---|
| ApplicationId | entity-backed-service-field | true |  |  |
| EntityCode | entity-backed-service-field | true |  |  |
| EventClassCode | entity-backed-service-field | true |  |  |
| EffectiveFrom | entity-backed-service-field | true |  |  |
| EnabledFlag | entity-backed-service-field | true |  |  |
| IndirectTaxOrWhtFlag | entity-backed-service-field |  |  |  |
| PartyTypeCode | import-resolved-owner-reference |  |  |  |
| PartyName | import-resolved-owner-reference |  |  |  |
| AllowExemptionsFlag | entity-backed-service-field |  |  | N |
| AllowManualLinRecalcFlag | entity-backed-service-field | true |  | N |
| AllowManualLinesFlag | entity-backed-service-field | true |  | N |
| AllowOffsetTaxCalcFlag | entity-backed-service-field | true |  | N |
| AllowOverrideFlag | entity-backed-service-field | true |  | N |
| CreatedBy | system-managed-read-only | true |  |  |
| CreationDate | system-managed-read-only | true |  |  |
| CtrlEffOvrdCalcLinesFlag | entity-backed-service-field | true | Y | Y |
| DefIntrcmpTrxBizCategory | entity-backed-service-field |  |  |  |
| DefaultRoundingLevelCode | entity-backed-service-field | true |  | HEADER |
| DetFactorTemplCode | entity-backed-service-field | true |  |  |
| EffectiveTo | entity-backed-service-field |  |  |  |
| EnforceTaxFromAcctFlag | entity-backed-service-field | true |  | N |
| EnforceTaxFromRefDocFlag | entity-backed-service-field | true |  | N |
| EnterOvrdInclTaxLinesFlag | entity-backed-service-field | true |  | N |
| ExmptnPtyBasisHier1Code | entity-backed-service-field |  |  |  |
| ExmptnPtyBasisHier2Code | entity-backed-service-field |  |  |  |
| LastUpdateDate | system-managed-read-only | true |  |  |
| LastUpdateLogin | system-managed-read-only |  |  |  |
| LastUpdatedBy | system-managed-read-only | true |  |  |
| OffsetTaxBasisCode | entity-backed-service-field |  |  |  |
| PerfAddnlApplForImprtFlag | entity-backed-service-field | true |  | N |
| ProcessForApplicabilityFlag | entity-backed-service-field | true |  | N |
| RecordTypeCode | entity-backed-service-field | true |  |  |
| RoundingLevelHier1Code | entity-backed-service-field |  |  |  |
| RoundingLevelHier2Code | entity-backed-service-field |  |  |  |
| RoundingLevelHier3Code | entity-backed-service-field |  |  |  |
| RoundingLevelHier4Code | entity-backed-service-field |  |  |  |
| TaxTolAmtRange | entity-backed-service-field |  |  |  |
| TaxTolerance | entity-backed-service-field |  |  |  |
| ApplicationShortName | read-only-application-reference |  |  |  |
| ApplicationId1 | read-only-application-reference |  |  |  |
| AllowTaxParamExtnFlag | entity-backed-service-field |  | N |  |
| AllowUserApiExtnFlag | entity-backed-service-field |  | N |  |
| DefTaxPointBasis | entity-backed-service-field |  |  |  |
| TaxVarianceCalcFlag | entity-backed-service-field |  |  |  |
| AllowRecCnsgnRcptFlag | entity-backed-service-field |  |  |  |
| WhtCalcPointFlag | entity-backed-service-field |  |  |  |
| TaxAuthInvCreationPoint | entity-backed-service-field |  |  | INVOICE |
| WhtCashDiscountApplFlag | entity-backed-service-field |  |  |  |
| TrxTaxWhtApplicabilityFlag | entity-backed-service-field |  |  |  |
| AcctRepTreatmentCode | entity-backed-service-field |  |  |  |
| InclusiveTreatmentCode | entity-backed-service-field |  |  |  |
| CalcVarianceFlag | entity-backed-service-field |  |  |  |
| EnableInclTaxCalcFlag | entity-backed-service-field |  |  |  |
| SrvcPrvdrName | import-transformed-service-provider-reference |  |  |  |
| ServiceProviderName | transient-service-provider-input |  |  |  |
| UseRoundedAmtForConvFlag | entity-backed-service-field |  |  |  |

COTO-28 reconciliation: explicit blank create ApplicationShortName/ApplicationId1 inputs remain blank in the candidate; saved derived values must match the unique verified mapping in the bound pre-load target baseline. A literal blank-to-generated alias difference is reported with source/context proof rather than falsely requiring a blank saved join. Wrong or absent saved values and unresolved mappings still fail. See native-create-contract.md; no other field receives this exception.
