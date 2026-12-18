# Activate Journal Entry Rule Set Assignments Defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Job identity | JobDefinition://oracle/apps/ess/financials/subledgerAccounting/shared/XLAABACR | XLAABACR request preparation and identity reconciliation | No job substitution; verify the deployed representation | verify_activation_job_contract |
| Scheduler application and product | application FscmEss and product XLA for XLAABACR | New request preparation | No substitution with the business subledger application name or ID | verify_activation_job_contract |
| submit.argument1 | AccountingMethodCode from the exact resolved accounting method; no open-filter default | Scoped normal request | No name-to-code guess or silent replacement of explicit intent | resolve_activation_method |
| submit.argument2 | ApplicationId from the exact target subledger application, serialized as STRING | Scoped normal request | No numeric ID reuse from another environment or FscmEss substitution | resolve_activation_application |
| submit.argument3 | AccountingMethodTypeCode from the same exact resolved accounting method as argument 1; do not rely on the report default S | Scoped normal request | No automatic owner/type selection or type copied from an unrelated method | resolve_activation_method |
| submit.argument4 | N, explicitly serialized with paramType STRING | Normal activation request preparation | Do not replace an explicit conflicting value silently; other modes require a separately supported contract. Do not serialize null, an empty string or omit this argument | |
| submit.argument5 | Y, explicitly serialized with paramType STRING when status-selection intent is omitted. This is the Incomplete Status Only selection for p_uncompile_only_flag | Normal activation request preparation | Explicit Incomplete Status Only Yes or Y maps to Y; explicit No or N maps to N; an explicit request to activate JERS in all statuses maps to N. Conflicting explicit selections block instead of applying a default | |
| Parameter types | STRING for submit.argument1 through submit.argument5; serialize the canonical numeric application ID as text and send explicit argument 4 and 5 values | Request parameter preparation | Do not rely on omitted parameters or Scheduler defaults for the selected mode | verify_activation_job_contract |
| Report Only | Do not use the hidden report P_REPORT_ONLY_MODE=N default as a read-only preview capability; the report's before-report loop invokes compilation | Preview or alternate-mode request | No implicit report-only execution | |

## Status Selection Mapping

| User Intent | Incomplete Status Only | submit.argument5 | What Happens |
|---|---|---|---|
| No status selection supplied | Yes by default | Y | Use incomplete-status-only activation |
| Incomplete Status Only Yes or Y | Yes | Y | Preserve the explicit incomplete-status-only request |
| Incomplete Status Only No or N | No | N | Include all JERS statuses in the selected method/application scope |
| Activate JERS in all statuses | No | N | Honor the explicit all-status request |
| All applications or all contexts, with no status selection | Yes by default | Y | Application/context breadth does not imply all statuses |
| All statuses together with Incomplete Status Only Yes | Conflicting | Unresolved | Ask which status selection is intended before an executable preview |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| XLAABACR.APPLY_DEFAULTS | decision | 20 | apply_default | resolved->XLAABACR.RESOLVE_REFERENCES;blocked->XLAABACR.HANDLE_ISSUES | XLAABACR.VALIDATE_INPUT | stop | Retain established parameter semantics and identify unresolved bindings; resolve canonical values through declared lookups before an executable preview |
