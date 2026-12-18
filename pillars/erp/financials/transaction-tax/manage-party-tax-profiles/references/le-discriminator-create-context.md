# LE fixed discriminator create context

Version Check: target export release `11.13.27.01.0`; exact indexed-source/deployed-binary parity is unverified. Code Reviewed On: authenticated Oracle Code Search, `FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64`, 2026-11-16 (America/Los_Angeles). EO/import handler index timestamp 2026-11-16; VO/base EO index timestamp 2026-11-14.

## Primary definitions

- Specialized LE EO, 12–16 (`LegalEntityTaxProfileEO.xml`, line 12) declares PartyTypeCode as DiscrColumn, DefaultValue FIRST_PARTY and IsUpdateable false. This supplies the fixed entity discriminator, not an editable option.
- LE service VO, 94–101 (`LegalEntityTaxProfileVO.xml`, line 94) binds the discriminator to LegalEntityTaxProfileEO and also marks it read-only.
- Inherited EO, 99–109 (`PartyTaxProfileEO.xml`, line 99) declares PartyTypeCode as a unique discriminator with while_insert behavior. The specialized LE override fixes its value and read-only status.
- LE import handler, 339–435 (`LegalEntityTaxProfileServiceAMImpl.java`, line 339) resolves LegalEntityIdentifier to PartyId at 368–384, updates primary keys at 407–410 and calls MigratorHelper.readXML at 417–419. No wrapper repair of blank PartyTypeCode was found.

## Serialization boundary

The task already declares FIRST_PARTY as the LE default. Native TC15 processing failed when its CSV discriminator was blank: getPartyTypeCode() was null during validation. The create adapter therefore supplies the source-declared constant explicitly, as fixed create context; it does not classify the attribute as generally writable. Only FIRST_PARTY is permitted. Omitted input defaults to that constant; blank, null or a conflicting discriminator blocks preparation. Do not allow arbitrary read-only fields, updates, owner-ID inputs, or constructor changes.

The source mapping plus native null failure supports this narrow package correction; successful target LE import is still an acceptance test, not a conclusion from source review. Retain exact-package approval, single submission, native diagnostics and fresh persisted-state checks. Existing CustomerTrnDefaultFlag input/defaulting is unchanged.
