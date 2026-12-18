# Defaulting boundaries

Task: Manage Accounting and Reporting Sequences. Run Book owns inputs and orchestration; core.data-loader owns approved writes. Source contracts do not prove current target values or live qualification.

## Standard Defaults

Apply the following developer-requested defaults when preparing a new assignment and the field is omitted. An explicit user value takes precedence, including a different value; validate that value under the existing field and reference rules. These are task preparation defaults requested by the developer on 3 December 2026 (SRC-USER-SEQ-DEFAULTS-20261203), not a claim about Oracle CSV omission behavior.

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ORA_GL_ACC_SEQ_ASSIGN_PARENT.BalanceType | A | Create a new assignment and BalanceType is omitted | No; preserve an explicit user value |  |
| ORA_GL_SEQ_ASSIGNMENT.BalanceType | A | Create a new assignment and BalanceType is omitted | No; preserve an explicit user value |  |
| ORA_GL_ACC_SEQ_ASSIGN_PARENT.AccountingEventType | All | Create a new assignment and AccountingEventType is omitted | No; preserve an explicit user value |  |
| ORA_GL_SEQ_ASSIGNMENT.AccountingEventType | All | Create a new assignment and AccountingEventType is omitted | No; preserve an explicit user value |  |
| ORA_GL_ACC_SEQ_ASSIGN_PARENT.DocumentCategory | All | Create a new assignment and DocumentCategory is omitted | No; preserve an explicit user value |  |
| ORA_GL_SEQ_ASSIGNMENT.DocumentCategory | All | Create a new assignment and DocumentCategory is omitted | No; preserve an explicit user value |  |

Preserve existing values when an update omits these fields. An explicit blank or clearing request is supplied input, not omission; retain its distinction and apply the existing field contract. A default does not make an insert-only or unsupported field updateable. All is the requested literal default input for AccountingEventType and DocumentCategory; do not silently convert it to null, blank, a wildcard or an unverified lookup code. Existing reference validation, application validators and candidate approval remain required. Read-only and derived fields remain application owned.

## Application-owned values and omission boundary

| Field | Application behavior | FSCR behavior | Sources |
|---|---|---|---|
| Header GaplessFlag | Read-only EO initial value G; seeded codes distinguish G from D | Do not accept an override or serialize an inferred CSV default | SRC-CODE-EO-SEQHEADER; SRC-CODE-SEQ-LOOKUP-SEED |
| Version SourceType | Read-only transient EO default S | No business override | SRC-CODE-EO-SEQVERSION |
| Assignment UseStatusCode | Normal-session setter creates NEW and preserves posted existing status | No implementor override; seed-data exception excluded | SRC-CODE-JAVA-SEQASSIGNMENT |
| Assignment ControlAttributeStructure | Derived by setStartDate from owning table prefix and event | Do not accept an independent override | SRC-CODE-JAVA-SEQASSIGNMENT |
| Other UI/EO defaults | UI current-date/selection defaults and EO declarations do not establish every CSV blank/omission path | Apart from the developer-requested preparation defaults above, do not inject inferred defaults. Require explicit required business input; retain exact CSV columns and trailing blanks. Runtime import qualification remains separate. | SRC-CODE-IMPORT-AM; SRC-CODE-DEPENDENCY-FINFUNACCTSEQAMIMPL |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SEQ.DEFAULTS | step | 40 | apply_default | success->SEQ.DESIGN;failure->SEQ.RETURN_ISSUES | SEQ.DEPENDENCIES | stop | create or update |
