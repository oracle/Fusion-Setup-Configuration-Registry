# Show current values during Learning Resources updates

Applies to supplier, classroom and instructor skills whenever the selected
workflow supports changing an existing resource or its related data. This is
an intake/display requirement, not authorization to enable an unsupported update.
Instructor updates follow the separate [maintenance extension](instructor-maintenance.md):
Training Supplier replacement and verified status transitions, including
[guarded inactivation](resource-inactivation.md). Person/name, clears and
DFF/provider-account changes remain unsupported.

## Read the selected record before asking for changes

After existing access and foundation gates permit reads, resolve the exact
resource and retain its server-returned identity. Read the current item through
the task's declared read-only provider. A search result containing just a name
or ID is insufficient evidence for an omitted field's current value.

Show the environment, selected resource name/number and the current values of
fields being discussed before requesting replacements. For a general update,
show the supported editable fields together. When the user names a field, show
that field's current value in the replacement question itself. Do not wait for
the approval proposal or for the user to ask what the current value is.

For example, use: **Contact — current: Alex Example (person number 12345).
Who should replace this contact? Enter a name/identifier or search for a person;
you may also keep the current contact.** Use only actual returned values in live
questions; the example is synthetic. Offer Clear only when the selected adapter
has verified support for it.

Follow the shared [readable question layout](interactive-intake.md#readable-question-layout-all-learning-resources): show the complete baseline in chat, select a field, then present one replacement question with actual line breaks and its current value. Never compress all fields and restrictions into one pop-up. This applies to all supported resource and related-material updates.

## Display and preservation rules

- Show readable reference labels and supported distinguishing identifiers for
  contacts, instructors, locations, suppliers and other reference fields. Reuse
  labels returned by the current item. Resolve missing labels only through a
  lookup explicitly permitted by the active workflow; keeping a contact must not
  trigger person discovery. If only the ID is available, show it and state that
  the display name is unavailable. Never infer a label from a previous record.
- Display an explicit returned null or empty field as **Not set**. A missing
  attribute, denied read, incomplete response or failed lookup is **Current value
  unavailable**, with the reason and next action. Never equate an unread value
  with blank. Resolve an unavailable baseline before preparing an affected update.
- In guided chat, put **Current: ...** in the same self-contained pop-up question
  as the request for the new value. A prior commentary or hidden artifact alone
  is insufficient. Keep is the default; omitted fields preserve existing data.
- When the user already supplied a replacement, show **Current → Proposed** and
  retain the answer. Ask again only to resolve ambiguity or an actual conflict.
  Do not make the user re-enter unchanged fields or repeat supplied changes.
- If an update-capable form/template is used, present the verified baseline as
  read-only context alongside its editable action/new-value inputs. Preserve
  strict Excel/DAT schemas: do not add unrecognized columns or treat displayed
  current values as upload input. Where the packaged template has no baseline
  display, provide the accompanying current-values table in chat. The existing
  creation-only editor remains creation-only.
- For supported related-material edits/removals, show the selected item's current
  title, description, URL/file label and visibility as applicable. Retain the
  adapter's supported operations and exact-item approval.
- Bind displayed values to the selected resource, environment and observation.
  On a target change or a provider-detected baseline change, show the new current
  values and reconcile retained intent through the existing rebase workflow.
  Follow existing expiry and preapproval comparison rules. Do not refresh or
  rebuild an immutable approved artifact as a side effect of this display rule.

Before approval, keep the existing before/after proposal, unchanged-field
preservation, clear-capability checks and exact task-owned approval. Current-value
display never submits a change, expands access or authorizes new update support.
