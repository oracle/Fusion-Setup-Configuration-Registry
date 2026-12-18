# Renewal and completion-validity business rules

Read for any Required renewal request or independent validity/prior-completion
policy. Source: requirements LAP-03/05/06.
The current [26D renewal choices](https://docs.oracle.com/en/cloud/saas/readiness/hcm/26d/lear-26d/26D-learning-wn-f52320.htm)
match the three choices below. [Learning Path renewals](https://docs.oracle.com/en/cloud/saas/readiness/hcm/26d/lear-26d/26D-learning-wn-f50730.htm)
also apply. Do not restrict renewals to Course/SPL or add a fourth rule.

## Interpret the request before native mapping

Numeric quantities may be numbers or numeric text. The shared local
`scripts/profile_values.py` helper accepts equivalent whole values such as `30`,
`"30"`, `30.0` and `"30.0"`, and prepares native integer quantities before Core
capture. It never truncates fractions, treats booleans as quantities, or removes
existing bounds. Identifiers, choice codes and immutable approval digests do not
use numeric quantity normalization.

Use [profile_renewal.py](../scripts/profile_renewal.py) on the structured business
groups. Interpret ordinary language with its source/meaning retained; ask about
ambiguous anchors rather than pretending a deterministic universal language
parser exists. The helper validates groups; it does not parse arbitrary sentences.
Continuous membership evaluation and recurring completion renewals are independent.

| Rule | Business group shape | Required meaning |
| --- | --- | --- |
| Due on a specific date | rule, cadence {number,unit=Years}, calendar {day,month}, start {number,unit,when} | Fixed annual due anniversary; independent opening offset |
| Starts on a specific date | rule, cadence {number,unit=Months/Years}, calendar {day,month only for Years}, due {number,unit,when=After start date} | Calendar start, then completion window. Monthly cadence excludes Years as due unit |
| Due relative to most recent completion | rule, due {number,unit,when=After most recent completion date}, start {number,unit,when} | Completion-relative due interval; never replace completion with its due date |

Start `when` supports After most recent completion date, After most recent
completion due date, and Before due date where exposed. Duration units are Days,
Months or Years. Renewal bounds are Days 1–9999, Months 1–99, Years 1–10.
Annual cadence uses Years. Monthly fixed starts on day 29/30/31 use product
last-day behavior; fixed annual day/month must be valid in the inspected picker,
which rejects February 29. Never assume a month is 30 days or a year 365 days.
Read the [source findings](profile-source-contract.md) for the established native
groups, calendar behavior and remaining deployment qualifications.

## Nine requirements interpretation examples

| Business instruction | Exact business interpretation |
| --- | --- |
| Annual, due every 2 February, open 30 days after latest completion | Fixed due; cadence 1 Year; calendar day 2/month 2; start 30 Days After most recent completion date |
| Every two years, due 31 December, start 60 days before due | Fixed due; cadence 2 Years; day 31/month 12; start 60 Days Before due date |
| Every three years, due 15 July, open one month after last completion's due date | Fixed due; cadence 3 Years; day 15/month 7; start 1 Month After most recent completion due date |
| Start annually on 1 April, give 30 days | Fixed start; cadence 1 Year; day 1/month 4; due 30 Days After start date |
| Start every three months on day 15, due 14 days later | Fixed start; cadence 3 Months; day 15; due 14 Days After start date |
| Start monthly on day 31, due seven days later | Fixed start; cadence 1 Month; day 31; due 7 Days After start date; disclose last-day behavior |
| Due 12 months after latest completion, open 30 days before due | Completion relative; due 12 Months After most recent completion date; start 30 Days Before due date |
| Due two years after completion, open one month after completion | Completion relative; due 2 Years After most recent completion date; start 1 Month After most recent completion date |
| Due 180 days after completion, open 30 days after its due date | Completion relative; due 180 Days After most recent completion date; start 30 Days After most recent completion due date; actual timeline must pass product nonoverlap checks |

An instruction such as “annually” without an anchor can use valid inherited
values; otherwise ask which of the three choices and for missing calendar inputs.
Changing a rule must reconcile explicit incompatible instructions and remove
obsolete dependent values from the submission representation. Rebuild the current
proposal; no earlier approval covers changed rules.

## Independent validity and prior completions

`validate_validity_and_prior` accepts a `validity` group, `prior` group and optional
`expire_current` and `begin`. Never equate renewals off with expiry Never. The
connected configuration adapter requires the effective `begin` (Completion date
or Due date), with its user/default origin retained. Expiry groups are:

- Never: `{mode: Never}`.
- Relative: `{mode: Relative date, anchor: Completion date|Due date, number, unit}`.
- Recurring calendar: `{mode: Calendar date, number, unit: Calendar Years, day, month}`;
  years 1–10 and a valid annual day/month under the inspected picker.
- Renewals on: `{mode: Derived from renewals}`; an independent expiry instruction
  conflicts and must be corrected rather than omitted.

An absolute `{mode: Specific date, date: YYYY-MM-DD}` remains Needs input: its
meaning is not silently converted into recurring calendar expiry. The inspected validity and
prior-completion controls independently establish Days 1–9999, Months 1–99 and
Years 1–10; the helper enforces those limits. ISO dates must not be silently
converted to the recurring Calendar Years plus day/month expiry group.

Prior rules are Reassign regardless, Before date, Older than duration, or Don't
reassign. Date/duration are conditional; cutoff cannot be in the future. Renewal
locks this policy to Reassign regardless. A conflicting user instruction requires
correction. Voluntary validity starts on Completion date; Due-date anchoring and
renewals are inapplicable. Completion expiry after new completion, on new due,
on new start, or calculated from renewal values must pass selected-type rules.

## Current configuration preparation and Core capture

The [public REST contract](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningassignmentprofiles-post.html)
exposes renewal/expiry fields. The inspected UI establishes the group/code
translation, while the declared Core readers must establish current writable
schema and exact applicable code sets. Use
[profile_configuration.py](../scripts/profile_configuration.py) as follows:

1. After the ordinary route/readiness/identity/privilege checks, obtain the current
   Core loader schema, Profiles Describe and complete choice observations through
   `resolve_assignment_configuration_choices` in the task lookup contract. Keep
   origin, principal, environment, learning identity, product date, aware current
   time and the validating user's IANA time zone bound to this preparation.
2. Supply `configuration_choices`, `profile_describe` and `validation_time_zone`
   with the structured models to `profile_preparation.review_for_proposal`.
   `prepare_configuration` checks codes, writable fields and observation age
   (default five minutes; never over thirty). It merges supported groups, removes
   obsolete inherited values and blocks explicit native/business conflicts.
   Existing default resolution must supply the models; this adapter invents no
   effective business defaults. Missing evidence/models remains blocking.
3. For renewal comparisons, use the actual aware validation instant and local
   IANA zone. `interval_days` follows the inspected JavaScript Date calendar
   overflow and elapsed-day ceiling, including leap/DST behavior; it never uses
   fixed month/year lengths. This checks UI nonoverlap, not future scheduling.
4. Use the existing Person/FILE/hierarchy native source builder and
   `bind_configuration_population` for its exact root import key. Rebuild the
   final business proposal after binding. The helper neither serializes nor
   uploads a payload. Keep preparation values and integrity digests in memory.
5. At Core `awaiting_task_rules`, run `validate_configuration_capture` on the
   **actual session records** and the exact selected configured-root batch. It
   rejects changed, injected, omitted, duplicate or extra configuration rows and
   stale evidence. Other task rules still check all remaining fields/children.
   Rebuild and recapture after a change; do not extend evidence age at capture.
6. Return all task-rule results to the same Core session. Core owns its immutable
   preview and approval, serialization, submission and receipt. Prepared status,
   digests and a Valid proposal row provide no execution authorization.

`validate_renewal` alone still returns execution_qualified=false. Only the
connected current-evidence checks can prepare its configuration for Core capture.
Source-to-deployment correspondence and live acceptance must be reported separately.

## Saved settings and fulfillment are separate

After terminal successful load, resolve the known supplied or generated profile
number and follow its returned same-origin item link through the declared Core
GET route under [the profile identity contract](profile-contract.md#generated-numbers-after-a-successful-create).
The load receipt need not contain a profile ID or item link. Call
`reconcile_configuration` with the retained captured preparation, current
context and `resolved_profile_number` when Fusion generated the number. It
checks exact profile number, positive saved profile ID, any supplied receipt
profile ID, independent learning identity, assignment type and every
configured setting, including fields that should have been cleared. Keep failed
or incomplete reads UNVERIFIED. A long load can use its original expectation for
readback; that historical expectation cannot authorize a new load.

The saved response is not identical to the create payload. Check the exact
server-derived renewal expiry representation and the source-qualified Don't
reassign completion default described in [source findings](profile-source-contract.md).
Those values do not authorize extra input fields or waive mismatched settings.

VERIFIED_CONFIGURATION means only the saved settings match. Audience expansion,
assignment processing, future renewal dates and fulfillment need their independent
readbacks. The comparator never qualifies ingestion. No passing unit test or
caller-supplied flag proves those outcomes.
For renewed paths, valid activity completion must be on/after the new cycle's
Start Date; earlier-cycle completions do not prove renewed fulfillment.
