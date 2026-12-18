# CAP proposal defaults, not Fusion server defaults

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CAP-P-DEFAULT | step | 30 | apply_default | passed->CAP-P-DESIGN | CAP-PROPOSAL | stop | Offline proposal output only |

## Default Rules

| Rule ID | When | Default | Override Allowed | Source |
|---|---|---|---|---|
| CAP-NAME | Name not supplied, known content group | cap_proposal proposes content group followed by Catalog; mark assistant-proposed and require review; reject generated text exceeding250 characters without truncation | Yes; supplied name preserved exactly | Packaged naming validation and approved proposal behavior |
| CAP-DESCRIPTION | Description not supplied, known content group | cap_proposal generates Catalog administration for followed by content group; mark assistant-proposed and review | Yes; supplied description preserved exactly | Packaged description and proposal behavior |
| CAP-VISIBILITY | Create visibility omitted | Propose Everyone, mark assistant-proposed and disclose before exact load approval; omitted update visibility remains unchanged | Explicit valid choice takes precedence; conflicts require clarification | User-confirmed UI-aligned default, 2026-10-05 |
| CAP-UNKNOWN | Ownership, contributors or resolved count unknown | Preserve unknown context/counts without a mandatory roster gate; no creator-only or universal management claim | Replace only from attributed input/evidence | Approved enhancement plan v3, 2026-09-25 |
| CAP-EXISTING | Existing/default candidate found | Suggest reuse/activation only with visible differences and unresolved access checks; never automatically create/delete | User may select a distinct new name and review | Packaged reuse rule and public Oracle guidance |
| CAP-SERVER | Preparing a root create with omitted optional inputs | Use source-backed omission contracts corroborated by target evidence; inherited HCM dates remain server-controlled, not synthesized DAT fields; verify exposed defaults after creation | No invented values or default-date assertions | references/create-source-contract.md and retained create validator |
