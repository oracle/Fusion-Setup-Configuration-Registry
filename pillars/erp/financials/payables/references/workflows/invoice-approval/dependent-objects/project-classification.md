# Project Classification attributes

A classification category/code and percentage assigned to a project.

SRC object code: `ProjectClassification`. Owner: Project Management. Synonyms apply only after selecting this object; an unqualified Amount, Manager or Name is not a unique attribute.

SRC workflow fact alias: `Project Classification`. The qualified SRC label is `<fact alias>.<SRC attribute display name>`. Use the exact SRC label for SRC matching; policy display names and synonyms are interpretation vocabulary. Labels are in English. Use the target environment's language-specific metadata for localized runs.

SRC codes are case-sensitive. A missing or ambiguous SRC code remains unresolved; do not substitute a Java property or database column.

| Policy display name | Unambiguous synonyms in this object | SRC attribute display name (exact) | SRC attribute code | Description |
| --- | --- | --- | --- | --- |
| Class Code Percentage | — | Class Code Percentage | `classCodePercentage` | Percentage assigned to the project classification. |
| Project Class Category | — | Project Class Category | `projectClassCategory` | Classification category used to qualify the project class code. |
| Project Class Code | — | Project Class Code | `projectClassCode` | Project classification code within its category. |
| Project ID | — | Project ID | `projectId` | Identifier of the classified project. |
