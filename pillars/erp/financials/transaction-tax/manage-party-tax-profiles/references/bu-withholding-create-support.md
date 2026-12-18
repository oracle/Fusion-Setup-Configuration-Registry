# BU withholding subscription create support

Version check: indexed source series `FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64`, index updated 2026-11-14. Reviewed on 2026-11-15 (America/Los_Angeles). Target export release: `11.13.27.01.0`; exact source-to-deployed binary parity is unverified.

## Field and create path

`WhtUseLeAsSubscriberFlag` is a source-backed input to the Business Unit Tax Profile FSM create path:

- Service VO, lines 508–513 (`BusinessUnitTaxProfileVO.xml`, line 508) binds the field to the primary BU entity without a view-level read-only restriction. Compare the complete attribute definition, not CSV header presence alone.
- BU EO (`BusinessUnitTaxProfileEO.xml`, line 4) extends PartyTaxProfileEO and contains no override for this attribute. Its restrictions on other flags remain unchanged.
- Inherited EO, lines 772–792 (`PartyTaxProfileEO.xml`, line 772) defines a one-character VARCHAR2/String attribute with default N and no read-only restriction.
- Inherited setter, lines 2035–2041 (`PartyTaxProfileEOImpl.java`, line 2035) writes the internal attribute. BU implementation, lines 43–78 (`BusinessUnitTaxProfileEOImpl.java`, line 43) delegates validation/create to the parent and does not override the withholding field.
- Import handler, lines 372–478 (`BusinessUnitTaxProfileServiceAMImpl.java`, line 372) resolves BU name plus EnterpriseId, supplies PartyId and reads the row through the same service VO. No field-specific suppression or replacement of the withholding subscription flag was found in this wrapper.

Together these definitions support inclusion in the create contract. Absence of read-only overrides is an inference from the complete reviewed definitions; it does not establish actual target import success. Keep the explicit package approval, one submission, row-log review and fresh same-task readback requirement.

## Validation boundary

Use the user-provided Y/N/NULL domain. Under USER-BU-FLAG-DEFAULT-NULL-20261115, omitted/null/blank input remains NULL in the design and is represented by an empty CSV cell; preserve explicit Y/N and never serialize literal NULL/None. The reviewed EO has an N default, which is separate from the latest skill/package NULL default. Verify the actual persisted result; do not promise database NULL from CSV serialization alone. No field-specific lookup validator was observed for this attribute, so do not attribute the user domain to a nonexistent validator.

This change permits only WhtUseLeAsSubscriberFlag in addition to existing supported BU fields. Other withholding fields retain their existing support status. No BU REST creation route is added. Verify both requested subscription flags in fresh FSM output before claiming persistence.
