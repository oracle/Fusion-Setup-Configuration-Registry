# Workflow submitter

Owner: workflow / identity. SRC object code: `Task`. This is separate from the invoice creator and requester.

SRC workflow fact alias: `Task`. The qualified SRC label is `<fact alias>.<SRC attribute display name>`. Use the exact SRC label for SRC matching; policy display names and synonyms are interpretation vocabulary. Labels are in English. Use the target environment's language-specific metadata for localized runs.

| Policy display name | Unambiguous synonyms | SRC attribute display name (exact) | SRC attribute code | Description |
| --- | --- | --- | --- | --- |
| Workflow Submitter | Approval workflow submitter | Workflow Submitter | `creator` | Identity of the person submitting the workflow. Resolve against the target workflow context. |
| Creator Display Name | Workflow task creator display name | Creator Display Name | `creatorDisplayName` | Display name of the workflow-task creator; use the identity separately from the name. |
