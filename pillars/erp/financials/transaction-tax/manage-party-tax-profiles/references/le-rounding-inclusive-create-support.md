# LE rounding and invoice-inclusive create support

Version Check: target export release `11.13.27.01.0`; indexed-source/deployed-binary parity is unverified. Code Reviewed On: authenticated Oracle Code Search, `FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64`, 2026-11-16 (America/Los_Angeles). Reviewed source index is 2026-11-16; the service VO footer is 2026-11-14. These facts establish source-backed create support; target import and persistence still require approved execution and fresh readback.

## Binding, persistence and import path

- LE service VO, 130–167 (`LegalEntityTaxProfileVO.xml`, line 130) binds RoundingLevelCode and RoundingRuleCode at 130–155, and InclusiveTaxFlag at 162–167, to LegalEntityTaxProfileEO without an IsUpdateable=false override.
- Specialized LE EO, 5–67 (`LegalEntityTaxProfileEO.xml`, line 5) extends PartyTaxProfileEO. InclusiveTaxFlag (27–36) is a writable one-character string with no declared default; RoundingLevelCode (47–56) is a writable string of precision 30 with default HEADER; RoundingRuleCode (57–67) is a writable string of precision 30 with default NEAREST.
- Inherited EO, 154–203 (`PartyTaxProfileEO.xml`, line 154) supplies persistent writable rounding attributes and validators ZX_ROUNDING_LEVEL / ZX_ROUNDING_RULE at 154–183. InclusiveTaxFlag at 189–203 is a writable one-character string using native ZX_YES_NO validation. This native validator is distinct from the user-selected ZX_INCLUSIVE_TAX preflight below.
- LE EO implementation, 143–181 (`LegalEntityTaxProfileEOImpl.java`, line 143) preserves the current/default rounding values when passed null (143–151 / 161–170); non-null inputs delegate to the parent. InclusiveTaxFlag directly delegates at 180–181.
- Inherited setters, 423–461 (`PartyTaxProfileEOImpl.java`, line 423) use setAttributeInternal for RoundingLevelCode (423–425), RoundingRuleCode (435–437) and InclusiveTaxFlag (459–461).
- LE import handler, 339–435 (`LegalEntityTaxProfileServiceAMImpl.java`, line 339) resolves LegalEntityIdentifier to PartyId at 368–384, invokes generic MigratorHelper.readXML at 417–419 and commits at 425–426. No stripping of these three attributes was found in the reviewed wrapper.

## Input and verification boundary

Permit only these three additional LE create fields. Materialize the source-backed rounding defaults HEADER and NEAREST when omitted/null/blank; preserve explicitly supplied canonical codes. Do not default InclusiveTaxFlag: omitted/null/blank stays unspecified, while explicit N or another validated code remains in the CSV. Retain CustomerTrnDefaultFlag's separate user N default and the fixed FIRST_PARTY create context.

Preflight all effective rounding values, including defaults, with ZX_ROUNDING_LEVEL and ZX_ROUNDING_RULE. Preflight a supplied nonblank InclusiveTaxFlag with user-selected ZX_INCLUSIVE_TAX under [the LE lookup contract](legal-entity-lookup-validation.md); do not replace this policy with native ZX_YES_NO or infer a fixed boolean domain. Native Fusion validation still applies at import. The source precision limits bound canonical code strings (rounding 30, inclusive 1); lookup membership and context remain required separately.

The offline zero-row helper accepts `--rounding-level-code`, `--rounding-rule-code` and `--inclusive-tax-flag` after workflow lookup resolution. It preserves resolved inputs and defaults in the actual row and asserts every effective create value. Its local success does not attest lookup membership, authorize import, or establish persisted values. Keep immutable Task Hook approval, one submission, native row diagnostics and fresh reconciliation of supplied/defaulted values. Apply the standing InclusiveTaxFlag blank acceptance in [the current flag policy](bu-le-fixed-create-flags.md); keep rounding values strict and report accepted omissions without claiming retention.
