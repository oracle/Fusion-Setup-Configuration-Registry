# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Export mode | template | The request explicitly asks for a new Manage Releases export and omits the mode | No. Use populated only when current setup data is explicitly requested | |
| Existing process mode | Mode in the original export workflow receipt | Resuming a process or checking a download without restating its mode | No. The original receipt governs | |
| Create Description | Empty text | A create request omits Description | No | |
| Update Number or Description | Exact saved value from the baseline | An update omits the corresponding field | No. A requested Description clear is the empty string | find_saved_release |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJT.RELEASES.DEFAULT_MODE | step | 20 | apply_default | resolved->PJT.RELEASES.VALIDATE_REQUEST | PJT.RELEASES.SELECT_SCOPE | stop | Resolve the eligible new export mode or use the original receipt mode |
