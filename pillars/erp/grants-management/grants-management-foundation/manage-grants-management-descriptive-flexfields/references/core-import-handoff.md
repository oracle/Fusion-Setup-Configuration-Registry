# Manage Grants Management Descriptive Flexfields: public Core import handoff

Task binding: `ORA_GMS_MANAGE_PROJECT_FOUNDATION_DESCRIPTIVE_FLEXFIELDS`, task name **Manage Grants Management Descriptive Flexfields**, and the active Run Book's selected positive sequence. This section covers native FSM import only; read-only lookups, manual work and separately declared Apps Common actions retain their own owners.

Use the installed `core/data-loader/SKILL.md` and `core/data-loader/task-hook/SKILL.md` as the execution authority. The commands below are templates from the repository root: replace PROJECT, SELECTED_SEQUENCE and CORE_FINAL_ZIP with the actual selected project, sequence and immutable artifact path returned by Core. Never invent a preflight, task context, preview, approval or validation envelope.

0. Establish one trusted, initialized active project before any artifact is read or written. Reject traversal, a different project, links in the project container/root/state/source/output ancestors, an existing output or changed project identity. Keep the same selected project throughout this operation and revalidate immediately before each persistence. Use the public artifact-registry preflight below for every new preflight, preview, approval, validation-envelope and diagnostic artifact; it is read-only and creates no artifact or approval. Stop before invoking Data Loader when a project/source/destination check fails. Do not infer an approved project root by resolving an untrusted link or use the loader's generic output path as project authorization.

```sh
python3 core/project-mgmt/artifact-registry-manager/scripts/project_artifact_paths.py --project-root project/PROJECT --output project/PROJECT/artifacts/core-preflight.json
```

Repeat that public preflight with each actual new output path immediately before its owning persistence. Source candidates must be existing regular, nonsymlinked files in that same selected project's artifacts subtree; retain their already verified immutable bytes/hash. The workspace/controller owns the trusted project-root identity; a changed or untrusted root requires fresh workspace validation, never a fallback destination. Core retains its archive-byte, checked-directory persistence, task, Run Book, preview and approval controls. This project-path gate grants no Fusion authorization and does not add another approval prompt.

1. Complete the task's input, target, privileges, source/export and business design prerequisites. Prepare locally, then let Core perform its source/metadata checks and persist its retained preflight and exact immutable archive. This invocation has no upload authorization:

```sh
python3 core/data-loader/scripts/upload_and_initiate.py project/PROJECT/artifacts/prepared.zip --preflight-envelope-output project/PROJECT/artifacts/core-preflight.json
```

Require the actual preflight to establish taskRouted=true, mappingComplete=true, selected target and the final archive's SHA256. The owning workflow parses/verifies preflight; the task does not construct or alter it. Missing/failed preflight blocks task validation.

2. Resolve this exact task with the public Task Hook:

```sh
python3 core/data-loader/task-hook/scripts/task_hook.py data-load --task-context project/PROJECT/artifacts/shared/runbook/current/task-context.json --task-name "Manage Grants Management Descriptive Flexfields" --sequence SELECTED_SEQUENCE
```

Read its executionGuide and every returned resource. A ready plan is not completed validation. Evaluate all applicable nodes in prerequisite/transition order on the exact Core-prepared immutable ZIP and independently qualified baseline/request/reference evidence. Reuse the task's archive-mode validators where supplied. Record actual findings and ordered ruleResults; never substitute a fixture event, a different task or an unevaluated passed result.

3. Build a preview from JSON with taskContextPath, taskName, sequence, finalData and the evaluated ordered ruleResults. finalData.archiveSha256 must equal Core's verified final artifact digest. Preserve task context and scope, any explicit supported waiver and its original failure evidence.

```sh
python3 core/data-loader/task-hook/scripts/task_hook.py build-data-load-preview --input-stdin < project/PROJECT/artifacts/evaluated-preview-input.json
```

4. Display the owning preview/Markdown unchanged. Only after the owning workflow has obtained approval for that exact target, operation and artifact, pass the returned preview to:

```sh
python3 core/data-loader/task-hook/scripts/task_hook.py approve-data-load-preview --input-stdin < project/PROJECT/artifacts/preview-result.json
```

5. Verify the same final artifact using the returned preview/approval:

```sh
python3 core/data-loader/task-hook/scripts/task_hook.py verify-approved-data-load-archive --input-stdin --archive CORE_FINAL_ZIP < project/PROJECT/artifacts/approval-result.json
```

Persist the returned taskValidationEnvelope object unchanged under a new project artifact; do not use the whole wrapper as that envelope or manually reconstruct its fields. Retain the verified digest and task/Run Book binding.

6. Delegate the approved retained-preflight submission to Core with that exact envelope. Pass only the same explicit properties/run-configuration options when applicable; the approved command accepts no original source, mapping or routing flags.

```sh
python3 core/data-loader/scripts/upload_and_initiate.py --approved-preflight-envelope project/PROJECT/artifacts/core-preflight.json --approve-upload --task-validation-envelope project/PROJECT/artifacts/task-validation-envelope.json
```

Do not reopen original sources, rebuild the archive or rerun lookups/rules after approval. A changed artifact, task, target or operation requires fresh applicable validation and approval. Do not duplicate the owning approval prompt. Return accepted initiation immediately; later status/readback uses the known native request identifiers and declared public owners, with no automatic replay or polling.

Offline contract tests use disposable synthetic projects, archives and rule outcomes to exercise this installed interface. They do not establish real preflight, business-rule evaluation, human approval, live Fusion acceptance or platform readiness.
