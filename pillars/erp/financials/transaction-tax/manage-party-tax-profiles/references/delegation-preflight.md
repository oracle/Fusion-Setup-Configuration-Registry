# PTP delegation preflight

This task-owned offline check verifies local preconditions before the existing
Manage Party Tax Profiles handoffs. It does not import or execute central
providers, authenticate, inspect credential properties or tokens, change runtime
settings, submit an import, or replace Data Loader/Task Hook. Keep all existing
business validation, selected-user checks, exact-package approval and fresh
reconciliation requirements.

## Select and bind the handoff

Use `scripts/delegation_preflight.py` with the existing selected implementation
project as `--workspace-root`, the explicit workflow environment label, one
operation below, and an independently reviewed SHA-256 for that operation's
public helper. The helper path is fixed by the operation; callers cannot select
an arbitrary executable, checkout, method or business object. Obtain the hash
from the approved source review, not from untrusted submitted data. Hash equality
establishes correspondence with that review, not that the code is safe.

| Operation | Existing public helper | Required declared destinations |
|---|---|---|
| `fsm-export` | `shared/setup-export/task-level-export/scripts/export_setup_task_csv.py` | One fresh `--output-directory` below the selected project's `exports/`; pass it as the exporter's `--output-dir`, with the exact project ID and `ORA_ZX_MANAGE_PARTY_TAX_PROFILES` task code. |
| `rest-read` | `core/fusion-api/rest-api-client/scripts/fusion_rest_client.py` | One fresh `--output-file`; pass it as the client's `--output` for an already authorized PTP lookup using GET. This is not a direct mutation route. |
| `third-party-sample` | `core/data-loader/scripts/generate_sample_dat.py` | One fresh `--output-directory`; pass it as the provider's `--output-dir` only after live PTP business-object registration and create-field validation. |
| `loader-import` | `core/data-loader/scripts/upload_and_initiate.py` | No file-based approval/output handoff. Supply at least the exact candidate and selected task context as separate `--input` files; use the central interactive session and approval contract. |
| `loader-status` | `core/data-loader/scripts/get_data_load_info.py` | One fresh `--output-directory`; pass it as `--diagnostic-log-output-dir` while retaining the original request/process identity. |

Supply every selected candidate, design, context or other non-secret input as a
repeated `--input`. Each is read through existing bounded, no-follow task I/O and
hashed into the receipt. Never supply credential properties, caches or token
files as task inputs. The helper does not read environment properties to verify
the environment label: the selected central authentication contract owns that
check. A declared environment string is not verified user identity.

## Host and artifact preconditions

Use an absolute host-approved Python interpreter and protected, reviewed
checkout. Start preflight with `-E -S -B` and
`-X pycache_prefix=<empty-private-directory>`. The prefix must already exist,
be empty, be owned by the current OS user with no group/other access, and be
inside the selected project. These flags avoid caller Python startup settings,
site customization and bytecode writes; the fresh cache prefix avoids existing
bytecode at normal helper locations. The host must establish these startup
conditions before loading the preflight script itself.

Clear caller Python and Node override variables. An explicit `FDOS_ROOT` must
match this checkout and `FDOS_PROJECT_ID` must match the selected project.
The preflight rejects conflicting overrides. Use the same checked interpreter,
startup flags, checkout and environment when invoking the declared provider.
Review nested runtimes and transitive helpers separately; the selected helper's
hash does not authenticate them. This is an assisted host contract, not a new
framework launcher or a sandbox.

All output and receipt parents must already exist as private directories owned
by the current OS user. All declared output destinations must be absent. The
check rejects traversal, symlink components, cross-project destinations,
existing files/directories, overlapping destinations and source conflicts.
It never creates a provider output or overwrites earlier evidence. Use the
existing project workflow to prepare private parent directories before this
check; the preflight creates only its exclusive mode-0600 report after every
local check passes. Unsupported safe-I/O platforms fail closed.

Example, with host-provided reviewed paths and hash:

```text
<approved-python> -E -S -B -X pycache_prefix=<project-root>/<empty-private-cache> \
  <task-root>/scripts/delegation_preflight.py \
  --operation fsm-export --workspace-root <project-root> \
  --environment <selected-environment> \
  --expected-helper-sha256 <independently-reviewed-helper-sha256> \
  --input <selected-non-secret-design-or-context> \
  --output-directory <project-root>/exports/<fresh-ptp-run> \
  --report <project-root>/<private-evidence-parent>/<new-preflight.json>
```

## Interpret the receipt

`LOCAL_PREFLIGHT_PASS` means the declared local paths, startup conditions and
selected source hash passed at the time of checking. The receipt binds the task,
operation, declared environment, project, helper digest, inputs and declared
outputs. A failed check returns nonzero without creating a receipt or delegated
output; prior files are preserved.

Before a handoff, the assisted caller must match the actual command to the
reviewed operation and checked paths, identify all implicit outputs, and repeat
preflight immediately after any input, source, destination or runtime change.
Keep checkout/workspace paths protected and quiescent between check and use.
This local check cannot prevent a different command, later filesystem changes,
or writes inside a delegated provider. It does not certify all provider output
paths, transitive code loading, arbitrary additional CLI options or Node runtimes.

The receipt deliberately records `executionAuthorized=false`,
`authenticationVerified=false`, `providerWritesConfined=false` and
`transitiveImportsVerified=false`. Preserve these limits in review and user
reports. Selected-Fusion-user cache binding remains a framework dependency gap;
forcing a login alone does not prove the expected user or all later cache reuse.
Mandatory security dispositions stay open until actual route evidence closes
them. A local preflight receipt is never import approval or merge clearance.
