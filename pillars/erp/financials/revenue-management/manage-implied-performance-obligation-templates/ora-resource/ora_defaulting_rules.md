# Preserve defaults and existing values

Keep the exported current-data ZIP as the baseline. Preserve untouched values, empty cells, IDs, translations, detail rows and metadata. The create form initially leaves Satisfaction Method, Enabled and Currency blank. The UI VO supplies Y for CreateNewObligFlag and ExemptedFromAllocation, and N for DeriveFrRelatedLineFlag and DevolvePoFlag. Verify explicit business choices before serializing these values. The import VO does not declare equivalent defaults. Do not clear values or remove omitted rows.

## Task Nodes

The input and design checks enforce these preservation rules.
