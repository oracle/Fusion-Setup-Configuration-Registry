# Cross-Validation Rules Input Reference

## Validation Ownership

The developer instructed on 2026-11-24 to skip task-level data validation because FBDI validates the entire data. This file is a format reference only and has no Task Nodes. Do not run its column, mandatory-field, length, date, operator, predicate or grouped-row checks before handoff. Do not reject source records from this reference or claim they have passed local business validation. Core Data Loader retains its independent source/archive safety and registered-route checks.

## Supported Inputs

Accept the named native sources GlCrossValidationRulesInt.csv and GlCrossValidationRules.zip. The expected package has GlCrossValidationRulesInt.csv at the root. Preserve supplied CSV/ZIP content; a CSV may be wrapped unchanged for native FBDI submission. Do not add a header or convert it to normal loader CSV/DAT.

The developer's format uses 14 business positions without a header. Description, From Date, To Date and the condition triple may be empty. A trailing comma, optionally followed by whitespace, is not an additional business field and must not trigger a task-level rejection or silent source rewrite. Oracle FBDI decides actual data acceptance.

## Natural-Language Input and Serialization

Natural-language creation is an additional input mode, authorized 2026-12-02. It prepares a new native CSV/ZIP through the parent skill. This reference has no Task Nodes and adds no pre-import data validator. A complete supplied file still follows the unchanged pass-through policy.

Collect the intended rule and missing exact technical codes/values and enabled preference before constructing it. A required fact that has never been expressed is a clarification request, not a failed Fusion data check. Do not invent a COA/segment mapping from a screenshot. The parent skill owns the authoring sequence; design policy owns condition-versus-validation semantics, and defaulting owns the limited generated-field choices.

Serialize new records in the 14 positions below with a standard CSV writer. Preserve string values and quote embedded commas/quotes. Do not produce a 10-column file, add a header, append Error Message Name from the UI, or add an extra business field for a trailing comma. The UI error-message name is not an input position; Rule Error Message is text in position 8. Package exactly GlCrossValidationRulesInt.csv at the root of GlCrossValidationRules.zip. These are construction instructions for new artifacts, not checks imposed on supplied data.

## Positional Contract (Reference Only)


| Position | Excel Column | Field | Interface Meaning | Mandatory | Maximum Length |
|---|---|---|---|---|---|
| 1 | A | Chart of Accounts Code | CHART_OF_ACCOUNTS_CODE | Yes | 30 |
| 2 | B | Action | IMPORT_ACTION_CODE | Yes | 30 |
| 3 | C | Name | RULE_CODE | Yes | 30 |
| 4 | D | Description | DESCRIPTION | No | 240 |
| 5 | E | From Date | START_DATE_ACTIVE | No | Date |
| 6 | F | To Date | END_DATE_ACTIVE | No | Date |
| 7 | G | Enabled | ENABLED_FLAG | Yes | 1 |
| 8 | H | Rule Error Message | RULE_ERROR_MESSAGE_TEXT | Yes | 240 |
| 9 | I | Condition Filter Segment Code | CONDITION_SEGMENT_CODE | Conditional | 30 |
| 10 | J | Condition Filter Operator | CONDITION_OPERATOR_NAME | Conditional | 30 |
| 11 | K | Condition Filter Values | CONDITION_VALUES | Conditional | 1000 |
| 12 | L | Validation Filter Segment Code | VALIDATION_SEGMENT_CODE | Conditional | 30 |
| 13 | M | Validation Filter Operator | VALIDATION_OPERATOR_NAME | Conditional | 30 |
| 14 | N | Validation Filter Values | VALIDATION_VALUES | Conditional | 1000 |

The 26D workbook's legacy comments describe some value fields as 4000 characters; the 26D interface definition and control file specify 1000. Use the narrower 1000-character contract. EDM meanings do not define accepted import codes.


## Customer CSV and Excel Preparation

These are customer preparation instructions, not executable pre-import checks. FBDI continues to validate business data. They do not authorize a load, another execution route or new task validators.

### Choose a Preparation Method

- **Oracle FBDI Excel workbook:** Obtain the current workbook through Find and Deliver the Official XLSM below; prefer delivery of the actual file when requested. This is the Cross-Validation Rules FBDI template, not a Hierarchies template or the separate desktop-integrated Create Cross Validation Rules spreadsheet. Record the retrieved workbook's documented release and match it to the customer's target release. No workbook is stored in this skill.
- **Simple Excel working sheet:** Enter the same 14 fields in columns A:N, then export the business rows to a native headerless CSV as described below. Ordinary XLSX/XLSM workbooks are preparation files, not this task's direct submission format.
- **Text/CSV editor:** Prepare comma-delimited UTF-8 records in the exact 14-position order below and save as GlCrossValidationRulesInt.csv.

### Find and Deliver the Official XLSM

This is an on-demand public-documentation workflow for template requests, not a Fusion metadata lookup or a mandatory import-validation step. Do not add it to the Task Hook or prevent an existing native CSV/ZIP from using its established route just because a documentation server is unavailable.

1. Open the [official Oracle Financials documentation entry point](https://docs.oracle.com/en/cloud/saas/financials/). Inspect the resolved release and available published updates. Select the latest published Financials release containing the FBDI guide; do not treat a search ranking, cached repository link or future-release announcement as proof of latest availability. Record the release and actual lookup date. If a different target release is known, state the difference and offer that release's documented template as the compatibility choice rather than silently substituting it for the latest.
2. Follow the actual All Books / File-Based Data Import (FBDI) for Financials navigation, then General Ledger / Cross-Validation Rules Import. Oracle may expose the book/topic through its table of contents or embedded navigation metadata. Resolve the actual topic link; numerical suffixes and book paths can change. Do not synthesize the next release's topic or XLSM URL from an old URL.
3. On that exact topic, follow File Links / XLSM template. Confirm the topic is Cross-Validation Rules Import, not Cross-Validation Combinations Import. Resolve the actual hyperlink and official HTTPS destination, including redirects. A link found in documentation proves where Oracle points, not that the binary downloaded successfully.
4. For a requested copy, select the next documented source with the [local workbook workflow](../references/local-file-workflow.md#workbook-retrieval-and-fallback). Retrieve bytes through the available public retrieval tool, checking the HTTPS destination before each redirect and sending no Fusion credentials. Pass the bytes and verified final URL to the local helper for inspection and safe publication. Use its returned path only on success. Preserve the original bytes, keep macros disabled and report the stage that failed.
5. Deliver the obtained workbook as a local attachment/file link where supported. Include the selected release, lookup date, official topic and exact source hyperlink, and whether the file was freshly retrieved or a fallback. If only the official hyperlink was obtained, label it link-only; do not claim that a workbook copy was delivered. Summarize the workbook-to-CSV steps below in the same answer.
6. On failure of latest discovery, a missing XLSM link, 404, network timeout, download rejection or unusable response, use the developer-approved [26D fallback page](https://docs.oracle.com/en/cloud/saas/financials/26d/oefbf/cross-validationrulesimport-3091.html). Pass its actual XLSM hyperlink and previously attempted URLs to the same helper. Label a recovered copy 26D fallback unless current discovery separately establishes 26D as latest. If publication fails after retrieval, resolve the local destination failure separately.
7. If the official fallback cannot supply the file, state the failed stage and that no workbook copy was retrieved. Follow When the Official Workbook Is Unavailable below. Never substitute an unverified local Downloads file, invent a workbook or claim a successful download.

If Oracle later changes the workbook's columns or generation controls, use that workbook's delivered instructions for customer preparation and explain any difference from this skill's historical 14-column reference. A template-discovery request does not authorize changing this skill's import contract, rewriting customer data or asserting compatibility for a new release.

### When the Official Workbook Is Unavailable

The reusable package contains no offline XLSM copy. A failed template download does not block supplied native CSV/ZIP input or natural-language file preparation.

| User Need | What Happens |
|---|---|
| Obtain the Oracle workbook | Return the official topic and discovered source link with the retrieval failure and release status. State that these are links only, not a delivered workbook. A clean official workbook supplied by the user may be used as their preparation file without adding it to the reusable package |
| Prepare data in Excel | Explain Using a Simple Excel Working Sheet below, including the 14-position field map, string preservation and headerless CSV export. This creates the supported native input without Oracle workbook macros |
| Prepare files from a rule description | Follow the parent skill's Natural-Language Creation flow and produce the native CSV/ZIP from the user's expressed construction facts. Collect only missing authoring facts; retain the existing FBDI validation delegation and Data Loader approval boundary |
| Supply an existing native CSV/ZIP | Continue the existing byte-preserving FBDI handoff. Public documentation availability is not a new prerequisite |

Do not label a simple working sheet, generated CSV or ZIP as Oracle's official XLSM. Workbook-specific generation controls remain available only when the customer has an actual Oracle workbook.

### Using the Oracle Workbook

1. Download or open the delivered XLSM copy selected above and note its release/fallback status. Read its Instructions and CSV Generation sheet. Fill the GL_CROSS_VALIDATION_RULES_INT sheet in the delivered column order. Keep the workbook's supplied headings, instruction rows, columns and macros intact; do not apply the custom-sheet header-removal instructions to this workbook.
2. Enter the customer's exact Chart of Accounts Code, rule name, intended action, enabled flag, violation message and condition/validation details. The workbook's tooltips explain the fields. Use technical segment codes rather than assuming display labels are accepted codes.
3. Use the workbook's Generate CSV File function according to its instructions to produce native FBDI data. If the customer uses its Validate function, that is their workbook preparation step; the skill still does not add task-owned validators. This guidance does not run macros or change Excel security settings on the customer's behalf.
4. For this skill, provide GlCrossValidationRulesInt.csv or the single-member GlCrossValidationRules.zip layout shown below. Oracle documentation also uses the generic archive name CrossValidationRules.zip; the archive name alone does not identify its contents. The FBDI member here is GlCrossValidationRulesInt.csv. Do not upload the XLSM itself or confuse a downloaded .ftxt/workbook review bundle with this native input package. Preserve the exported business CSV bytes when packaging.

### Using a Simple Excel Working Sheet

1. Use one worksheet with 14 columns A:N in the Positional Contract table's order. You may use the exact Field labels as a temporary first-row guide in the working XLSX. Keep that labeled workbook as your editable copy; the final CSV must have no header/title/instruction rows.
2. **Before entering data, format the input cells as Text.** This preserves codes such as 0410, prevents scientific notation/rounding of long identifiers, and keeps dates literal. Enter dates as YYYY/MM/DD, for example 2026/12/02, or leave them empty. Formatting a number after its leading zeros were lost does not restore the original code; re-enter it from its source. Do not type an apostrophe as part of the exported value.
3. Enter literal values rather than formulas, merged cells or formatted display values. Use INSERT for a new/upserted rule and Y or N for Enabled. Do not use UI checkbox text, an Excel TRUE/FALSE value, or an undocumented UPDATE action. INSERT may update an existing name, so choose the intended rule name deliberately.
4. Leave optional Description, From Date, To Date and condition fields empty when appropriate; do not type NULL, N/A or the words Leave blank. Keep their column positions. An empty condition means the validation applies to the whole COA; use it only when that is the intended rule.
5. For the selected rule's filters, use the exact FBDI operator labels. For a prohibition such as department 0410 cannot use account 6300, the condition is DEPT_CODE / Equals / 0410 and the required validation is ACCT_CODE / Does not equal / 6300, assuming those are the customer's technical codes. FBDI lists use semicolons, such as 0410;0420, inside one cell. An explicit Between range uses a hyphen, such as 6300-6399. Do not use the desktop spreadsheet's comma-list or <> shorthand as FBDI operator values.
6. Make an export copy containing only the data rows in A:N. Remove your optional guide-header row from that copy only. Save/export the active sheet as CSV UTF-8, comma-delimited, named GlCrossValidationRulesInt.csv. Renaming an XLSX file to .csv does not convert it. If Excel uses the regional list separator, choose an export method that actually produces commas; do not replace semicolons globally because they may be legitimate value-list separators.
7. Open the exported CSV in a text editor for your preparation review: its first line should be business data, with empty fields kept in place. Excel's CSV exporter normally quotes text containing commas or double quotes; retain that CSV quoting. Do not reopen and resave through Excel in a way that drops code zeros or changes dates. An existing trailing comma with optional whitespace is accepted by this skill without a separate task rejection; it is not a new business column and does not require rewriting a supplied source.
8. Attach that CSV to the skill, or package the same bytes in the ZIP layout below. Data Loader still owns source/archive safety, registered-route identification and load approval; FBDI owns target-data acceptance.

### Rules Spanning Multiple Rows

For several filter lines belonging to one rule, repeat the same Chart of Accounts Code, Action, Name, Description, From Date, To Date, Enabled and Rule Error Message in columns A:H on every line. Place the relevant condition/validation predicates in I:N; keep empty positions instead of shifting columns. Reuse the same name only for lines of that same rule. Give different rules their own names. Do not turn a complex AND/OR or exception requirement into extra rows by guesswork; ask the NLP mode to help express the intended rule when needed.

### Synthetic CSV Example

This row means department 0410 cannot use account 6300, with Enabled = Y and empty description/effective dates. SYNTH_COA, DEPT_CODE and ACCT_CODE are synthetic technical codes; replace them with the customer's exact values. The consecutive commas preserve the empty D:F columns. This is an illustration, not a downloadable template or a target-verified rule.

```csv
SYNTH_COA,INSERT,DEPT0410_NO_ACCT6300,,,,Y,Department 0410 cannot use account 6300.,DEPT_CODE,Equals,0410,ACCT_CODE,Does not equal,6300
```

### ZIP Layout

```text
GlCrossValidationRules.zip
  GlCrossValidationRulesInt.csv
```

Put only that CSV at the archive root, with no parent folder, workbook, control file or extra metadata files. A standalone CSV is also accepted; the skill can wrap it unchanged for the native FBDI route. Keep working XLSX/XLSM copies outside the submission ZIP.

### Customer Prompts

- "Give me a copy of the latest official Cross-Validation Rules FBDI XLSM and explain how to generate its CSV. If it cannot be retrieved, explain the limitation and help me prepare the native CSV/ZIP."
- "Explain how to prepare my cross-validation rules file in Excel, including the 14 columns and blank fields."
- "Prepare the FBDI ZIP from my attached GlCrossValidationRulesInt.csv without changing its contents. Do not import yet."
- "Import my attached GlCrossValidationRules.zip into the selected Financials environment using the approval workflow."

## Sources

Developer's confirmed 14-position contract and latest instruction to delegate validation to FBDI. [Oracle 26D workbook](https://www.oracle.com/webfolder/technetwork/docs/fbdi-26d/fbdi/xlsm/CrossValidationRulesImportTemplate.xlsm), [26D control file](https://www.oracle.com/webfolder/technetwork/docs/fbdi-26d/fbdi/controlfiles/GlCrossValidationRulesInt.ctl) and [26D interface schema](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glcrossvalidationrulesint-10061.html). Required/conditional labels and lengths above describe the format; they are not executable local rules.

NLP format documentation rechecked 2026-12-02 against [Oracle 26D detailed FBDI processing](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/how-cross-validation-rules-import-data-is-processed.html). FBDI lists use semicolons and ranges use hyphens; the separate desktop-integrated spreadsheet is not this route.

Template delivery guidance was updated 2026-12-02 at the developer's request to remove the bundled XLSM while retaining official retrieval and native CSV/ZIP preparation. Historical 26D links in Sources document the existing field reference; they are not the primary discovery policy for future releases.
