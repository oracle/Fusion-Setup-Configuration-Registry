# Email template execution boundaries

## Helper origins

Offline tools resolve helper directories from their own canonical source path.
They promote the expected search directory before resolving each helper.
They reject a loaded helper whose module origin or file differs from the expected source.
This does not protect an interpreter or repository controlled by an attacker.
Core authentication and other transitive helper implementation reviews remain outside this task.

| Imported module | Expected repository source | Use |
|---|---|---|
| `campaign_archive` | This task's `scripts/campaign_archive.py` | Offline bounded archive and CSV operations |
| `filter_new_campaign_templates` | This task's `scripts/filter_new_campaign_templates.py` | Offline filtering and tests |
| `build_status_transition_archive` | This task's `scripts/build_status_transition_archive.py` | Offline status preparation and tests |
| `generate_message_design_code` | This task's `scripts/generate_message_design_code.py` | Creation code generation and tests |
| `contract_helpers` | `pillars/hcm/hcm-communicate/tests/contract_helpers.py` | Offline contract-test assertions |
| `processing_limits` | `core/data-loader/scripts/processing_limits.py` | Existing Core processing service |

These are repository helper references, not declarations of external package versions.
The task adds no downloaded package for these imports.
This inventory does not certify upstream provenance, licensing, or transitive dependency completeness.
The pasted audit's third-party findings require origin classification by the audit owner.
Do not fabricate external licenses or mark the audit semantically complete from this inventory.

## Offline output creation

Explicit offline destination paths remain supported outside the project directory.
The filter rejects existing destinations, final symlinks, and input/output aliases.
It creates archives and summaries exclusively, without replacing existing files.

Where directory-relative no-follow operations exist, the filter pins existing parent directories before processing.
It opens later-created components relative to those handles and rejects intermediate symlinks.
Renaming or replacing the visible parent cannot redirect creation into a replacement directory.
Pinned directory handles close on success and failure.

Platforms without these directory APIs retain exclusive creation and canonical parent checks.
Those platforms require destination ancestors to remain controlled by the invoking user.
They do not receive the POSIX ancestor-race guarantee.
No portable Python standard-library primitive provides that same directory-handle behavior on every supported platform.

## Live route

Campaign creation and status transitions use the retained Employee Communications FSM session.
The public session contract is [Communicate setup data session](../../references/communicate-setup-data-session.md).
Its adapter is `employee-communications/scripts/communicate_setup_data_session.py`.
The manifest declares FSM import mode; Core owns captured input, approval, and submission.
`ora_design_enforcement.md` requires status-only deltas and fresh verification exports.
Review unresolved routing candidates against those callers and the selected import mode.
This note records route evidence without attesting merge approval.
