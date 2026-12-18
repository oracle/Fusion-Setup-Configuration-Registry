# Publisher on Learning Path creation

`learningItemPublisher` stores a code from `ORA_WLF_PUBLISHER`, not its display
meaning. Apply this policy to direct creation requests and workbook intake;
never change Publisher during an unrelated existing-path update.

- Omitted or blank: use `ORA_LEARNING_DEPT` without a wrong-publisher warning.
- Explicit code/text: fetch the complete current lookup through Core Apps Common
  Lookups on the logged-in target. Prefer an exact code; otherwise match the
  trimmed meaning case-insensitively and uniquely. Require enabled status and
  current validity dates, then write the resolved code.
- Unknown, ambiguous, disabled or expired explicit selection: notify the user,
  use `ORA_LEARNING_DEPT` and continue creation. Retain the original input and
  warning in the existing preview/result flow. No separate correction question
  or publisher-only approval is required.
- A failed/incomplete lookup read is a technical issue, not proof of wrong input.
  If the default itself is unavailable or disabled, report that readiness issue
  instead of sending an invalid value.

Use `learning_path_publisher.resolve(request, reads)` before preparing canonical
rows. The existing foundation collector invokes it for Learning Path creation.
It uses the Core-backed reader's complete paginated GET of:

`/fscmRestApi/resources/11.13.18.05/commonLookups/ORA_WLF_PUBLISHER/child/lookupCodes`

Keep original intent across final revalidation. Validate the resolved Publisher
against fresh `ORA_WLF_PUBLISHER` choices and current loader/Describe mapping.
Include it in exact captured-row checks and post-create field readback. Never
serialize a display meaning. This is a Learning-local policy, not a new write route.

The Learning workbook session returns explicit invalid-publisher notifications
as `learningWarnings` on its rules-accepted event. Show these to the user before
the unchanged Core approval preview; Core's compact table does not display task
warnings. Direct assisted workflows must likewise disclose `reference_warnings`.
