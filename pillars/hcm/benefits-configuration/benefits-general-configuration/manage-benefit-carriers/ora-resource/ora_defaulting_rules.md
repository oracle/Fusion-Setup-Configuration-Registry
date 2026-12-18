# Manage Benefit Carriers Defaulting Rules

Source: developer-selected route and explicit Create transfer defaults. Apply
the three Create defaults before input validation and Data Loader preflight.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| dataloader_import_mode | HDL | Task routing | No; reject a conflicting route | |
| businessObject | benefitPlanCarriers | Task routing | No; reject another object | |
| TransferUserName | DEFAULT | Every Create row; apply before input validation and metadata-driven source validation | Yes; always replace a supplied value in Create without prompting | |
| TransferHostName | DEFAULT | Every Create row; apply before input validation and metadata-driven source validation | Yes; always replace a supplied value in Create without prompting | |
| TransferType | SFTP | Every Create row; apply before input validation and metadata-driven source validation | Yes; always replace a supplied value in Create without prompting | |
| Identity, operation and destructive scope | No default | Identity or requested operation is missing | No | |

For Create, apply these defaults whether the three inputs are omitted, blank,
null or supplied with another value. Use the normalized values for validation,
preview and the approved load. These defaults do not authorize an upload.
Do not apply the Create defaults to updates or other operations; preserve their
supplied values without prompting for missing transfer inputs. Do not default
TransferTypeMeaning from TransferType or change its independent optional lookup.
Do not infer any other carrier default. If current metadata rejects a field or
value, stop with the metadata/validation diagnostic instead of asking for a
replacement value or silently changing the declared defaults.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_CARRIER.APPLY_DEFAULTS | step | 5 | apply_default | applied->BEN_CARRIER.VALIDATE_INPUT;blocked->BEN_CARRIER.RETURN_ISSUES | none | stop | For every Create row always set TransferUserName=DEFAULT, TransferHostName=DEFAULT and TransferType=SFTP before validation without prompting, replacing any supplied values; for other operations preserve supplied values without applying Create defaults |
