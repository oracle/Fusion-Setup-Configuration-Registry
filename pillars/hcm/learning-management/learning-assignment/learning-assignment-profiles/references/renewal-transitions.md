# Renewal edit field ownership

Qualify the selected target's current Describe, complete registration and captured
rows before each new edit. Preserve the unchanged LOCAL identity as addressing
data; reject a changed identity and every unrequested or non-updateable business
field. A root-only edit does not require an unused Criteria mapping.

- Enabling renewals omits the independently derived expiry group.
- Fixed-due rules omit start-calendar fields; fixed-start rules omit due-calendar
  fields; relative rules omit both calendars. Readback verifies the corresponding
  server-owned resets. A yearly-to-monthly fixed-start edit explicitly clears the
  old start month when required by the current mapping.
- Fixed-start edits use the current enabled `ORA_RENEW_NONE` option rather than
  retaining an incompatible before-expiry option or relying on a nullable reset.
- Required explicit clears use Core's `#NULL` encoding. Literal text `null` is not
  that marker. Do not apply blanket null removal.
- Resolve transport types from current Describe and registration. A decimal
  business value advertised as a string is not a reason to force JSON numbers.

Run the normal current checks and Core's immutable preview and approval for a
fresh request. Reconcile an accepted or uncertain attempt by its original receipt;
do not replay it. Preserve observed failures and obtain attributable diagnostics
before claiming their cause or correction. Verify the saved rule, derived resets,
all omitted settings and learner outcomes through the existing completion owner.
