# Seeded Event Types

Display this table when the user asks the Manage Billing Extensions skill for
seeded Event Types.

**All Event Types listed below have Prepayment Indicator = No.** This is the
user/SME-confirmed business classification for this skill. Non-prepayment alone
does not establish eligibility for a Billing Extension's selected process.
Apply the process-exclusive eligibility rule in
[Reference lookups](../ora-resource/ora_reference_lookups.md#seeded-event-type-selection-fallback).
Both-classified rows remain in this seed-data listing but are not eligible
fallback selections for either process.

| Event Type Name | Event Type ID | Invoice Only / Revenue Only / Both |
|---|---:|---|
| Fee | 1 | Both |
| Invoice Fee | 2 | Invoice Only |
| Revenue Fee | 3 | Revenue Only |
| Milestone | 4 | Both |
| Invoice Milestone | 5 | Invoice Only |
| Revenue Milestone | 6 | Revenue Only |
| Invoice Progress | 7 | Invoice Only |
| Revenue Progress | 8 | Revenue Only |
| Other | 9 | Both |
| Other Invoice | 10 | Invoice Only |
| Other Revenue | 11 | Revenue Only |

## Source and interpretation

Source: `fusionapps/prj/pjf/db/data/PjfAllSetup/EventTypeSD.xml`.
Exclude EventTypeId 31 and 32 and any row with PrepaymentIndicator Y.
Interpret InvoiceFlag / RevenueFlag as Y/Y = Both, Y/N = Invoice Only,
N/Y = Revenue Only. The source XML stores an explicitly null
PrepaymentIndicator for the retained rows. The No classification above comes
from the user's explicit SME confirmation, not an interpretation of that null
or a claim that the XML/export contains N.

When REST and the declared Event Types CSV export cannot derive an event or its
required classification, use this list as the user-selected seeded fallback in
[Reference lookups](../ora-resource/ora_reference_lookups.md#seeded-event-type-selection-fallback).
Reuse a compatible seeded Event Type the user already chose; otherwise display
the table and ask them to select one. Only a process-compatible selection resolves
the fallback; listing a Both-classified row does not make it selectable.

This list does not prove a current target lookup succeeded or override an
observed target rejection. Do not create an Event Type or start a live
lookup/export merely to display the table.
