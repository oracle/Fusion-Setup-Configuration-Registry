# Attachment category defaults and preservation

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| CategoryName and UserName | No generated value; require supplied creation values | Create | No |  |
| ApplicationId | Write the verified PJF application registry ID 10037 explicitly on every create. Reject a conflicting supplied value. Preserve the stored value on permitted updates | Create | No | verify_native_category_application |
| ModuleId | No automatic assignment from APPLICATION/PJF search context | Create | No |  |
| Description | No default; omit whole column when not requested; reject explicit blank/null clearing | Create or update | No |  |
| Unchanged mutable fields | Omit whole non-key column to preserve; native included blank requests null, but reject UserName/Description blank/null in this skill | Update | No |  |
| Identity and audit | System-managed; never populate CategoryId or fabricated creator/timestamps | All native sources | No |  |
| Associations | Retain unrelated pairs; omitted lists do not delete | Every request | No |  |
| Dates | No category business effective dates; do not invent retirement dates | Every request | No |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PCAC.DEFAULTS | step | 40 | apply_default | passed->PCAC.DESIGN;failed->RETURN_ISSUES | PCAC.DEPENDENCIES | stop | Every request |
