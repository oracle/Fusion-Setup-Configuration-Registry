# Funds capture payment method dependencies

Source authority: reviewed exact-task FSM metadata, ADF service/EO contracts and Oracle documentation identified below. Validation of supplied values and package structure uses those explicit contracts. Live values require the named read-only resolver; cached examples are not target authority.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| FCPM_DEPENDENCY | step | 20 | resolve_dependency | passed->FCPM_LOOKUP;failed->FCPM_STOP | FCPM_INPUT | stop | Selected task request; apply only the conditional source rows relevant to the request |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Same-task baseline | Obtain current task export using the declared shared export workflow |
| 2 | Target parent and exact child identity | Resolve existing parent or explicitly requested parent create; do not create prerequisite master data implicitly |
| 3 | Requested reference fields | Use lookup resource; DFF mapping only when nonblank semantic input is requested |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| FCPM_INSTRUMENT | Instrument type | Conditional | InstrumentType selected or defaulted | Verify | Supported read-only lookup | resolve_instrument_type | General lookup population is broader than qualified funds-capture use cases | Review actual business use and active canonical code | InstrumentType |
| FCPM_LANGUAGE | Installed language | Conditional | Translation operation | Verify | Supported read-only lookup | resolve_installed_language | Do not assume every language is installed | Select installed active language | Language; SourceLang |
| FCPM_PARENT | Exact parent | Yes | Child or translation operation | Satisfied | Fresh same-task export or explicit parent create in normalized design |  | Prevent cross-parent or cross-flow mutation | Resolve parent identity before child values | PaymentMethodCode; PaymentChannelCode |


Source: SRC-CODE-02/09/10/11/12/14/15, SRC-DEEP-ASSOC-ATTR, SRC-DEEP-ASSOC-TL. Association owner metadata does not establish deletion/cascade behavior. Do not require or materialize all nine seed attributes automatically. Omitted child rows are preserved, not deleted.
