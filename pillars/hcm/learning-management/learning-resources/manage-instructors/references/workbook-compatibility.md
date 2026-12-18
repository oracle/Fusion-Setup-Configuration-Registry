# Windows technical workbook generation

For internal Instructor workbooks or a reusable Location dependency, use the
Instructors-local adapter rather than the generic workbook generator:

```powershell
python pillars/hcm/learning-management/learning-resources/manage-instructors/scripts/resource_workbooks.py Location --properties core/auth/fusionEnv.properties --environment <environment> --target <origin> --output-dir <private-runtime-directory> --token-cache auto --no-open-browser
```

Use `learningInstructors` instead of `Location` for technical Instructor workbooks.
The target and environment must match the selected properties. The adapter creates
the editable, attribute-details and key-fields XLSX files, including every live
schema section. These are internal artifacts; continue to present the friendly
Instructor intake workbook to customers.

Reuse `learning_resource_workbook.py`, introduced in commit `54de0cd31`, for all
three files. It closes ZIP handles before replacing files on Windows. The Core
attribute-details writer delegates to its own serializer, so passing only the
editable workbook through the Learning writer does not resolve the whole batch.

Core still supplies authentication, exact registered business-object metadata,
sample rows, attribute descriptions, XLSX-to-DAT conversion, source validation and
transactional batch publication. The adapter neither patches Core globals nor
uploads data. Publish the batch only after both editable workbooks validate.

This changes workbook generation only. Preserve the owning workflow's Location
access, address, duplicate, source validation, load approval and readback checks.
Do not treat successful generation as creation or upload authorization.
