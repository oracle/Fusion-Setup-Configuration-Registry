# Learning Common setup guidance

Use this reference to answer setup questions before opening execution details.
Read the selected task for its actual recommendations and limitations. A clear
answer explains what to decide, when a setting applies, where to configure it
and how to check the result. General advice needs no tenant connection; an
assertion about current configuration does.

## What Learning profile options need configuration?

Start with the Learning experience and business policies. Explain that the
review below is a planning recommendation; the actual change list depends on
current settings, supported choices and the customer's decisions. Read
[administrator profile values](../manage-administrator-profile-values.md),
especially its questions, Redwood grouping and on-demand code map.

1. **Review the administrator experience.** Discuss the seven documented
   Redwood management options together: catalog listing, assignments, courses,
   learning paths, self-paced learning, resources, and categories/topics.
   Recommend a consistent enabled experience where supported; preserve valid
   exceptions. Keep Grow a separate decision. Summarize settings already
   enabled and retain noneditable values.
2. **Choose calendars and invitations.** Decide whether learners, specialists
   or both need calendars and whether invitations need customization. Treat
   ICS templates independently of Outlook integration. Check Site language
   when the selected synchronization process requires it.
3. **Choose instructor-led behavior when relevant.** Review advanced meeting
   options for the selected provider, the attendance-confirmation experience
   and how early learners should join. Explain the supported choices; don't
   translate an attendance label into a guessed stored value.
4. **Set optional policies deliberately.** Discuss checklist notifications,
   Grow recommendations, repeat training and analysis-based assignments only
   where relevant. A BI folder is a prerequisite for the last use case, not a
   universal setup requirement. Integration, template and schedule work remain
   separate follow-up tasks.
5. **Leave operational tuning for its use case.** Review search or processing
   settings for a defined need. Keep Support-directed player/SCORM tuning out
   of a routine rollout recommendation. Preserve the completion-rollup caution.

For each relevant group include exact codes from the task file alongside the
decision and reason. Avoid interrogating the user about every option. If scope
is unknown, give the useful overview first, then ask which experience or
delivery capability they want to configure. For a narrow request, answer that
request directly.

Navigation: **Setup and Maintenance > Tasks > Search > Manage Administrator
Profile Values**. Before a change, verify the definition, level, editability,
current value and overrides. After an approved change, read the value back and
test the affected learner or specialist experience. These are separate checks.
See [Oracle's profile reference](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/profile-options-for-oracle-learning.html).

## How do I set up Learning Common?

Use this as a recommended review order, not a fixed execution dependency or a
requirement to configure every foundation. Keep broader Learning rollout work
with the offering's [stage handoffs](setup-capability-handoffs.md).

| Step | Decision and action | Completion check |
| --- | --- | --- |
| 1. Profile choices | Agree the experience and policies above; inspect existing values before preparing a delta. | Approved values read back and relevant experiences tested. |
| 2. Business vocabulary | Review [lookups](../manage-common-lookups.md) used by the selected processes. Reuse suitable reasons; add only an agreed business distinction. | Correct meanings, dates and translations appear in the intended business action. |
| 3. Additional attributes | Identify a reporting, search or page requirement before designing [DFF segments](../manage-descriptive-flexfields.md). Resolve [value sets](../manage-value-sets.md) first where needed. | Deployed segments accept and display the intended values. |
| 4. Search | For agreed searchable attributes, review [indexes](../manage-search-indexes.md), publication, ingestion and the Search Views handoff. | Relevant personas can find and filter representative permitted items. |
| 5. Audit | Agree which supported objects and attributes require [audit policies](../manage-audit-policies.md). | An authorized test change produces the expected audit evidence. |
| 6. Access and operations | Confirm [persona and data scopes](security-decisions.md); hand off applicable schedules, integration and extension work to their owners. | Positive and negative access tests and the selected operation's completion evidence. |

Use the task files for navigation and supported execution boundaries. A task
with an incomplete automation contract can still provide documented manual
guidance, but the assistant must not operate a browser or substitute a REST
call to execute it. The catalog's Audit Types entry has a distinct unresolved
identity; it is not a shortcut to Learning audit policies.

## Source and response discipline

Distinguish three kinds of statement: public Oracle product behavior, this
skill's implementation recommendation, and verified tenant state. Cite a
specific public page for the first; label the second as advice; state the
evidence and observation time for the third. Use the [public source index](taxonomy-and-sources.md)
for relevant pages, checking the latest available guide for a changing feature.
Do not call a setting mandatory, missing or configured from a documentation
page or a sample workbook alone.

Keep a first answer proportionate: a short sequence with reasons, conditional
steps, navigation and validation. Explain any limit when it affects the user's
next action. A general question does not start a tenant assessment or mutation.
