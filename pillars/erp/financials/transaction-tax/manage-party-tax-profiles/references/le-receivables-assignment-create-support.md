# LE Receivables registration-assignment create support

Code reviewed on 2026-11-15 (America/Los_Angeles): `FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64`, index 2026-11-14. Target export release `11.13.27.01.0`; exact deployed binary parity unverified.

The LE FSM create input is `CustomerTrnDefaultFlag` (Assign third-party tax registration number during Receivables transaction creation).

- LE service VO, 552–557 (`LegalEntityTaxProfileVO.xml`, line 552) binds the field to LegalEntityTaxProfileEO without a read-only override.
- LE EO (`LegalEntityTaxProfileEO.xml`) extends PartyTaxProfileEO and contains no override of this attribute.
- Base EO, 847–858 (`PartyTaxProfileEO.xml`, line 847) defines the one-character String/VARCHAR2 column CUSTOMER_TRN_DEFAULT_FLAG without a read-only restriction or DefaultValue.
- Base setter, 2119–2121 (`PartyTaxProfileEOImpl.java`, line 2119) delegates to setAttributeInternal. LE implementation (`LegalEntityTaxProfileEOImpl.java`, line 46) delegates create to its parent; no field-specific override was found.
- Import handler, 339–435 (`LegalEntityTaxProfileServiceAMImpl.java`, line 339) resolves the identifier, supplies PartyId and reads the same VO through MigratorHelper.readXML; no field-specific suppression was found.

These definitions support allowing the field on LE create. The writable interpretation follows the binding plus absence of restrictive overrides in the reviewed definitions; a generated setter or template header alone is insufficient. Y/N/NULL validation and the missing/null/blank N default are standing user rules, not a claimed EO default or unobserved lookup validator. Preserve explicit Y/N in the CSV, retain provenance for default N and verify persisted output after exact-package approval and successful processing. Do not claim target import or persistence success from source review alone.

Only this LE field is added. Existing rounding/inclusive inputs retain their separate support checks; BU and third-party create contracts are unchanged. For verified zero-row LE exports, prepare_le_create.py carries the flag via its optional customer_trn_default_flag argument / --customer-trn-default-flag option (default N), rather than discarding the requested flag.
