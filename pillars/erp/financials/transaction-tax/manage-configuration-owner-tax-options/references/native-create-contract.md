# Native create field contract

Source: required-branch service VO, EO and import hook (SRC-COTO-FPH-SERVICE-VO, SRC-COTO-FPH-EO, SRC-COTO-FPH-IMPORT). Operation support and field support are separate. Table entries describe import mapping; native acceptance is verified only by an approved import and fresh export.

| Field | Create role | Required input | Entity default serialized explicitly |
|---|---|---|---|
| ApplicationId | Resolved portable key; mode may be explicitly blank | Yes |  |
| EntityCode | Resolved portable key; mode may be explicitly blank | Yes |  |
| EventClassCode | Resolved portable key; mode may be explicitly blank | Yes |  |
| EffectiveFrom | Resolved portable key; mode may be explicitly blank | Yes |  |
| EnabledFlag | Resolved portable key; mode may be explicitly blank | Yes |  |
| IndirectTaxOrWhtFlag | Resolved portable key; mode may be explicitly blank | Explicit blank or I/W |  |
| PartyTypeCode | Resolved portable key; mode may be explicitly blank | Yes |  |
| PartyName | Resolved portable key; mode may be explicitly blank | Yes |  |
| AllowExemptionsFlag | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| AllowManualLinRecalcFlag | Explicit mapped create value; resolve referenced codes when supplied | Yes |  |
| AllowManualLinesFlag | Explicit mapped create value; resolve referenced codes when supplied | Yes |  |
| AllowOffsetTaxCalcFlag | Explicit mapped create value; resolve referenced codes when supplied | Yes |  |
| AllowOverrideFlag | Explicit mapped create value; resolve referenced codes when supplied | Yes |  |
| CreatedBy | System-managed audit; blank CSV cell | No |  |
| CreationDate | System-managed audit; blank CSV cell | No |  |
| CtrlEffOvrdCalcLinesFlag | Explicit mapped create value; resolve referenced codes when supplied | Yes | Y |
| DefIntrcmpTrxBizCategory | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| DefaultRoundingLevelCode | Explicit mapped create value; resolve referenced codes when supplied | Yes |  |
| DetFactorTemplCode | Explicit mapped create value; resolve referenced codes when supplied | Yes |  |
| EffectiveTo | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| EnforceTaxFromAcctFlag | Explicit mapped create value; resolve referenced codes when supplied | Yes |  |
| EnforceTaxFromRefDocFlag | Explicit mapped create value; resolve referenced codes when supplied | Yes |  |
| EnterOvrdInclTaxLinesFlag | Explicit mapped create value; resolve referenced codes when supplied | Yes |  |
| ExmptnPtyBasisHier1Code | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| ExmptnPtyBasisHier2Code | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| LastUpdateDate | System-managed audit; blank CSV cell | No |  |
| LastUpdateLogin | System-managed audit; blank CSV cell | No |  |
| LastUpdatedBy | System-managed audit; blank CSV cell | No |  |
| OffsetTaxBasisCode | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| PerfAddnlApplForImprtFlag | Explicit mapped create value; resolve referenced codes when supplied | Yes |  |
| ProcessForApplicabilityFlag | Explicit mapped create value; resolve referenced codes when supplied | Yes |  |
| RecordTypeCode | Explicit mapped create value; resolve referenced codes when supplied | Yes |  |
| RoundingLevelHier1Code | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| RoundingLevelHier2Code | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| RoundingLevelHier3Code | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| RoundingLevelHier4Code | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| TaxTolAmtRange | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| TaxTolerance | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| ApplicationShortName | Resolved application alias; never independent identity | No |  |
| ApplicationId1 | Resolved application alias; never independent identity | No |  |
| AllowTaxParamExtnFlag | Explicit mapped create value; resolve referenced codes when supplied | No | N |
| AllowUserApiExtnFlag | Explicit mapped create value; resolve referenced codes when supplied | No | N |
| DefTaxPointBasis | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| TaxVarianceCalcFlag | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| AllowRecCnsgnRcptFlag | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| WhtCalcPointFlag | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| TaxAuthInvCreationPoint | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| WhtCashDiscountApplFlag | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| TrxTaxWhtApplicabilityFlag | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| AcctRepTreatmentCode | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| InclusiveTreatmentCode | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| CalcVarianceFlag | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| EnableInclTaxCalcFlag | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| SrvcPrvdrName | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| ServiceProviderName | Explicit mapped create value; resolve referenced codes when supplied | No |  |
| UseRoundedAmtForConvFlag | Explicit mapped create value; resolve referenced codes when supplied | No |  |

The required business controls without entity defaults are never silently inherited. UI initial values may be proposed and confirmed, then written explicitly into the package. Known Y/N choices do not turn every field ending in Flag into a boolean. Native dates, rounding-gap, positive amount, override/tolerance, withholding-combination, owner-scope, provider-application and application-alias checks apply before packaging.

ApplicationId1/ApplicationShortName are read-only reference attributes. They may be supplied only as independently resolved context that agrees with ApplicationId; omission is permitted by this package implementation and saved aliases are verified through the joined reference. Do not copy source EBS application IDs.

The five audit headers are retained but new-row cells stay blank; their HistoryColumn declarations establish system ownership. This is not a claim that an unexecuted FSM candidate has already populated its audit values. No known required business field relies on blank-cell default behavior.

## Native source boundaries

The owner import hook resolves PartyName and PartyTypeCode to a PTP, then uses AltKey remapping and MigratorHelper.readXML. Its first() behavior does not prove uniqueness. Prove exact owner/profile identity before load. Copy mode is not used to create a prerequisite. Provider aliases and optional reference fields require current, context-matched evidence when supplied.

COTO-34 enforcement (`SRC-COTO-APPLICATION-TARGET-MAPPING`): a supplied nonblank ApplicationShortName must agree with the unique populated native target application join in the selected, environment-checked, hash-bound FSM baseline. Matching numeric IDs alone do not validate a short name. Reject contradictions and unknown/inconsistent/ambiguous mappings. Standalone request inspection requires `--application-baseline` for this evidence; request-provided row lists/mapping dictionaries do not prove target provenance. Missing aliases never justify guessing a mapping. Joined aliases remain excluded from updates.

Final load readiness additionally requires existing-owner/PTP evidence bindings under owner-evidence-contract.md. A structurally valid draft is not proof of prerequisite readiness. Missing PTPs block before candidate publication/approval; separate profile creation and fresh validation are required.

## Blank joined application aliases in saved-state reconciliation

Blank create ApplicationShortName/ApplicationId1 cells mean that the read-only joined context is unset in the package, not that a saved application reference must be cleared. Keep all56 headers and original candidate bytes. For explicit blank alias value requirements, resolve expected saved values from the independently selected pre-load native target export; the selected environment, baseline SHA and native schema remain mandatory. Require a consistent complete ApplicationId/ApplicationId1/ApplicationShortName join and a bidirectionally unique application/short-name mapping. Never derive the mapping from the newly imported row or a caller assertion.

Only the matching saved short name and semantically equal numeric alias pass. Missing saved aliases, missing evidence, inconsistent aliases, ambiguous forward/reverse joins and wrong saved values fail, including when both input and persisted aliases are blank. Capture raw differences and COTO.DERIVED_APPLICATION_ALIAS.VERIFIED_TARGET mapping proof in the reconciliation result. Ordinary blanks/nonblank requests and update restrictions retain their existing behavior. This does not introduce create defaults, rewrite archived requirements or permit alias updates. Source: SRC-COTO-BLANK-DERIVED-ALIASES.
