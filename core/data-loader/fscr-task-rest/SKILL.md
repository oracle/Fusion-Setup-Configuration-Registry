---
skill_id: "core.data-loader.fscr-task-rest"
name: "FSCR Task REST Execution"
description: "Report the unavailable legacy Task REST route on 26.10.main without executing a Fusion operation."
layer: "core"
type: "advisory"
execution_mode: "advisory"
owner_team: "Central platform team"
inputs:
  - "task_context"
  - "operation"
  - "draft_payload"
  - "rule_results"
  - "execution_approval"
outputs:
  - "execution_result"
  - "validation_result"
  - "diagnostics"
persists_project_state: false
side_effects: []
required_privileges: []
---

# FSCR Task REST Execution

## Purpose

Retain this skill ID as a compatibility notice for callers that still reference
the legacy direct Task REST workflow. **This route is unavailable on
`26.10.main`.** It does not execute REST operations or validate their payloads.
Previously supplied inputs, rule results, or execution approval cannot enable
this missing route.

## Preflight and Route Availability

Stop as soon as a caller selects this skill. Task Hook on this branch exposes
only the Data Loader lifecycle:

- `data-load`
- `build-data-load-preview`
- `approve-data-load-preview`
- `verify-approved-data-load-archive`

It has no direct Task REST payload-validation or execution command. Do not
invoke a similarly named pillar-local command as a substitute: those commands
belong to their own task-specific workflows.

Do not call Describe, authenticate, invoke a REST client, build an executable
preview, upload an artifact, or initiate a load through this compatibility
notice. Do not skip the missing gate or treat user approval as its replacement.

## Failure and Recovery

Report `execution_result.status` as `blocked`, `validation_result.status` as
`not_run`, and diagnostics with stage `preflight` and failure class
`catalog_or_metadata_mismatch`. Include this skill ID, the supplied task and
operation identifiers, and the reason: the selected release has no supported
Core Task REST validation and dispatch route.

The calling project workflow records the gap through its existing diagnostic
and run-recording process. This notice does not create a project or persist
artifacts itself. No retry or polling applies because no operation starts.

The next action is a framework-owned implementation and review of the missing
route, or an explicit return to the caller's canonical router to select a
separately supported workflow and complete that workflow's prerequisites and
approval checks. Do not automatically convert a requested direct REST action
into a Data Loader upload or another execution route.

Existing supported Data Loader workflows continue through
[`core.data-loader`](../SKILL.md) and
[`Task Hook`](../task-hook/SKILL.md); this notice does not alter their validation,
preview, approval, upload, or initiation sequence.

## Redaction

Report only the supplied non-sensitive task and operation identifiers and the
route-availability diagnostic. Never print or persist credentials, tokens,
private keys, full draft payloads, or sensitive customer data. Do not request
credentials or additional approval for this unavailable route.
