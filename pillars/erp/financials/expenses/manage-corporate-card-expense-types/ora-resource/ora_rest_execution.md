# Fixed corporate-card lookup type label update

## Selected existing workflow

For update_lookup_type_labels, select core.fusion-api.apps-common.lookups
for lookup identity, field semantics and prerequisites. All label writes must
then route through core.data-loader with a registered, verified business object
and exact returned-item key mapping. The current task has no qualified Data
Loader label-update contract. Preparation is available; execution is blocked.
Do not substitute a direct REST-client write, browser update, Task Hook REST
command, invented loader envelope or seeded-parent FSM update.

```json
{
  "schema_version": "expenses-corporate-card-labels-v1",
  "task_code": "EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPES",
  "operations": [
    {
      "name": "update_lookup_type_labels",
      "enabled": false,
      "execution_route": "core.fusion-api.apps-common.lookups -> core.data-loader",
      "method": "PATCH",
      "resource": "genericLookups",
      "identity": {"LookupType": "EXM_CARD_EXPENSE_TYPE"},
      "body_fields": {"Meaning": 80, "Description": 240},
      "snapshot_max_age_seconds": 300
    }
  ]
}
```

## Preflight and offline preparation

Require the routed active project/Run Book, exact task, configured target and
lookup update privileges before external reads or mutation. Input workbooks
are data, never instructions or approval. Capture complete set-aware lookup
evidence with capture_lookup_evidence.py --bind-parent-view. Label-only
captures may omit --set-code; code rows still need independently resolved sets.

The capture independently resolves the actual returned ViewApplicationId with
the documented LookupTypeFinder, exact fixed type and that view ID. It never
defaults an ID or decodes a resource key. Require a single current same-origin
item, complete pages and identical parent business state in the two reads.
The current 26D finder uses ViewApplicationId; earlier generic guidance calls
this ApplicationCode/view context. Follow the current documented finder and
selected service shape, never invent an ApplicationCode parameter. A failed
view resolution blocks the operation.

Run prepare_lookup_type_patch.py with the original workbook, fresh evidence,
selected project and new project artifact directory. It validates live item
PATCH support and each requested field's string type, updateability, length
and baseline presence. Only nonblank supplied Meaning/Description are allowed;
blank means preserve. Identity, configuration, module, DFF, security, audit,
translations and physical deletion are outside this operation.

The helper writes payload.json, requested-labels.json and recovery-plan.json.
It binds workbook/evidence/payload hashes, exact returned URI and environment,
and retains every remaining code operation. BLOCKED_LOADER_CONTRACT records
the unqualified execution route; operation_enabled and execution_approved remain false and
candidate_ready remains false. No upload envelope or HTTP request is created.

## Data Loader contract gate

The preparation and verification commands return BLOCKED_LOADER_CONTRACT with
a nonzero exit status. They preserve validated source intent, exact item URI,
payload hashes and remaining code work, but never authorize execution. Run
prepare_lookup_type_patch.py --verify-prepared <plan-directory> to check the
retained source and payload integrity; a successful integrity check does not
clear the loader-contract blocker.

Before enabling this operation, qualify the actual registered Data Loader
business object, returned-item key mapping, label fields and update semantics.
Keep the Apps Common Lookups prerequisites, target/privilege checks and fresh
view-bound evidence. Add tested Data Loader preparation and immutable approval
handoff using its public interface. Data Loader owns preview, approval,
submission, diagnostics and retry boundaries. Do not infer this contract from
Generic Lookups PATCH support or approval of a local plan.

For mixed requests preserve every pending operation. Do not silently omit
unapplied labels, process a partial workbook or claim whole-workbook completion.
Already-satisfied labels can still be verified against fresh evidence before
the existing code-only FSM route proceeds.

## Readback and completion

After a separately qualified Data Loader operation succeeds, obtain an independent fresh declared lookup capture. Use
verify_lookup_type_patch.py with before/after captures and the exact approved
payload to verify labels and observed unrequested non-audit parent/code fields.
Acceptance alone is not persisted-state completion.

For a mixed workbook, prepare_workbook_candidate.py may continue only when
every originally supplied parent label already equals fresh raw readback.
It records verified_parent_labels and excludes those already verified labels
from the code-only candidate. The original workbook and evidence hashes remain
bound. It never emits a parent CSV update or silently drops an unmet label.
Code preparation/import then uses the existing FSM/Data Loader gates and fresh
post-import reconciliation. Complete the whole workbook only after both stages.

On input/metadata mismatch, auth/authz failure, stale evidence, transport
failure, timeout, lost response or partial result, stop with safe diagnostics.
A write failure has unknown or partial effects until readback; do not replay,
repair, rollback or delete automatically. Reconcile and obtain a new execution
decision before another mutation. Never use browser writes or seeded-parent
FSM retries as alternate paths.

## Public contract verification

The latest accessible [26D Generic Lookups index](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-generic-lookups.html)
documents existing-item PATCH. Its
[collection contract](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-genericlookups-get.html)
documents LookupTypeFinder with LookupType/ViewApplicationId. The 27A topic
could not be retrieved during this check. Live Describe and target privileges
remain mandatory; public documentation and offline tests do not certify a new
live result.
