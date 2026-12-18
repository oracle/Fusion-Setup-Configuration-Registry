# BU/LE create flag defaults and FSM omissions

Source ID: USER-BU-LE-FLAG-DEFAULTS-OMISSIONS-20261117 (explicit user instruction).
This supersedes the earlier forced codes for the listed fields. Defaults apply
when input is omitted, JSON null, empty or whitespace; preserve valid supplied
values. Package defaults do not prove native persistence.

| FSM field | BU default | LE default |
|---|---|---|
| SupplierFlag | N | NULL |
| CustomerFlag | N | NULL |
| SiteFlag | N | NULL |
| ProcessForApplicabilityFlag | Y | NULL |
| InclusiveTaxFlag | NULL | NULL |
| ReportingAuthorityFlag | N | NULL |
| CollectingAuthorityFlag | N | NULL |
| SelfAssessFlag | N | NULL |
| AllowOffsetTaxFlag | N | NULL |
| UseLeAsSubscriberFlag (use_le_as_subscriber_flag) | blank / NULL | NULL |
| WhtUseLeAsSubscriberFlag (wht_use_le_as_subscriber_flag) | blank / NULL | NULL |

Materialize defaults in the design and candidate with provenance. Represent NULL
as an empty adapter string and empty FSM CSV cell, never literal NULL or None.
Preserve valid supplied Y/N instead of forcing the default. Supplied LE
InclusiveTaxFlag retains ZX_INCLUSIVE_TAX lookup validation; do not replace it
with a new fixed Y/N domain. Other listed flags accept Y/N or genuine null/blank;
invalid supplied codes still block. User-authorized optional FSM inputs do not
establish writable product metadata or change the genuine target schema.

For newly created BU profiles, a fresh saved/exported blank for any of the first
nine flags is an accepted FSM omission. For newly created LE profiles, this
standing acceptance covers all eleven listed flags. Record requested, candidate
and actual values plus the policy source and each accepted omission; do not
describe an omitted value as retained. A different nonblank saved code fails.
The candidate must contain resolved requested/default values, and target
existence must be independently verified. This policy cannot excuse a missing
row, missing/inconsistent evidence, wrong environment/release or baseline changes.

BU UseLeAsSubscriberFlag and WhtUseLeAsSubscriberFlag are exceptions: keep both
in the final CSV, preserve supplied Y/N and leave them blank if not supplied.
Reconcile both exactly; saved omission/mismatch is not waived. Do not request
omission approval again for covered fields. Standing acceptance does not mean
that product-side retention is fixed.

Fields outside this table retain their rules: LegalEstablishmentFlag is fixed
N for BU/LE; FirstPartyLeFlag is fixed N for BU and Y for LE. Keep OU/FIRST_PARTY
discriminators, LE Receivables assignment N and HEADER/NEAREST rounding defaults,
the gross-amount omission rule, existing-profile skips, THIRD_PARTY/SITE
derivation, Task Hook and exact-package import approval.
