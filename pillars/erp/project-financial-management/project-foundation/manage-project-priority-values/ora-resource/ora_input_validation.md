# Project Priority input validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Execution context | Exact task, project, configured target and requested operation | Missing context | Use the selected project workflow; service-default language requires no separate input | Every request | |
| New priority | LookupCode and Meaning | Missing identity/label | Obtain the actual business values; do not derive Meaning | Create | |
| Standard update | Exact existing LookupCode as locator and at least one non-key managed field | Missing identity or change | Obtain the unchanged code and explicit business-field changes; Meaning is a display label, not the key | Update | |
| DFF-only update | Exact LookupCode and nonempty dff | Missing DFF intent | Resolve the requested deployed fields | update_dff | |
| Parent text update | operation update_lookup_type and changes containing Meaning and/or Description | Missing requested parent fields | Obtain explicit parent-label intent, separate from code records | update_lookup_type | |
| Parent REST access | operation update_lookup_security and changes containing only RestAccessSecured | Missing access choice | Obtain Anonymous, Authenticated or Secure explicitly; never choose a setting to repair an access error | update_lookup_security | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Code request shape | operation create/update/update_dff; channel auto/rest/fsm; delivery configuration/native-package; records 1–500; reject duplicate JSON keys and unknown properties | Code operations | |
| Parent request shape | operation update_lookup_type/update_lookup_security; channel auto/rest/fsm; configuration or native-package delivery, except explicit REST cannot deliver a native package; service-default language; nonempty changes; no records, replacement identity or mixed parent/code effects | Parent operations | |
| Scope and code | Optional LookupType must equal PJF_PROJECT_PRIORITY_CODE; code nonblank string at most 30 characters, no controls; code spelling/protection is design policy | Every record | |
| Meaning | Nonblank string at most 80 characters; required on create | Supplied or required | |
| Description | Nonblank text at most 240 characters, or explicit null/empty string on create to leave empty. Explicit null on code update or update_lookup_type requests a clear, subject to nullable target metadata and the selected route's clear contract | Supplied | |
| Tag | Ordinary nonblank text at most 150 characters, preserve exact text; create accepts null/empty string to leave empty; explicit null allowed on update | Supplied | |
| EnabledFlag | Business input accepts boolean or Y/N; normalized native value is Y/N; blank/null invalid | Supplied | |
| Dates | Valid YYYY-MM-DD calendar dates, or null/empty string on create to leave empty; native separator normalization is representation-only; explicit null allowed on update | Supplied | |
| DisplaySequence | Finite JSON number from 0 through 999999999999999999 inclusive; validate the original number against these bounds before discarding the fractional part toward zero to produce the native integer. Preserve original numeric input as exact decimal number text with its encoding when read from JSON, and record the normalized integer separately. Reject booleans, non-finite numbers, negative numbers and nonempty numeric strings. Null/empty string on create leaves empty; update null requests a clear; omission preserves current state. Presence/default rules belong to ora_defaulting_rules.md; native clear encoding belongs to ora_reference_lookups.md | Supplied | |
| Presence | Create optional Description, Tag, dates and DisplaySequence accept explicit null or empty string; preserve supplied presence and original input. Whitespace-only text remains invalid. Update omissions preserve the current value; explicit null is distinct from omission and handling is field-specific | Every record | |
| DFF shape | Nonempty dff object with exact resolved segment names and nonblank text values; update_dff excludes standard changes; unknown deployed attributes require resolution | DFF intent | resolve_project_priority_dff_metadata |
| Parent allowlist | update_lookup_type accepts Meaning/Description only; update_lookup_security accepts the business access choice only; keys, Module, configuration level, code fields, DFFs and audits are excluded | Parent operations | |
| Excluded input | Reject LookupCode or LookupType replacement, identity rename, delete, translations and project assignment. Parent fields are accepted only by their separate allowlisted parent operation; code requests cannot alter parent/security state | Every request | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Shape or required input invalid | issues | Stop before dependent reads | |
| Requested operation outside contract | unsupported | Return unsupported without alternate route | |
| Input valid | valid | Resolve execution context and apply declared normalization | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFPR.INPUT | step | 10 | validate_input | valid->PJFPR.CONTEXT;issues->PJFPR.ISSUES;unsupported->PJFPR.UNSUPPORTED | none | stop | Every request; apply task-owned business input schema |
