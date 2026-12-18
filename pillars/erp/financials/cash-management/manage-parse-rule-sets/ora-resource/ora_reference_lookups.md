# Manage Parse Rule Sets Reference Lookups

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_existing_identity | Create duplicate check and update selection | Fresh exact-task full baseline plus complete portable key | Exact case-sensitive parent name; child tuple includes parent, expression, source, target and transaction code | Existing row and complete unrequested values | Zero on update: clarify missing target; one: continue; many: clarify ambiguity |
| resolve_seeded_parse_choice | Flag, SourceField or TargetField supplied | 26.10 seeded values in the owning lookup domain below | Exact code or unique case-insensitive trimmed label in that domain only | Owning CSV field code | Unknown or ambiguous: ask bounded clarification; never choose a code |
| resolve_transaction_code | Nonblank TrxCode supplied | Target-environment Cash Management transaction-code setup and source import resolver | Exact TrxCodeTrxTypeAltKey, which contains TrxCode only | Service resolves TransactionCodeId into TrxCodeId; never emit numeric IDs | Zero: missing prerequisite / application error; ambiguous evidence: clarify; do not invent a REST path |

## Seeded Choice Domains (26.10)

The seven 27A additions documented in references/parse-field-release-compatibility.md are not available on 26.10 and are excluded from both domains below and the executable descriptor. Column existence does not establish lookup membership. MANDATE_ID remains a distinct legacy code; never alias it to MANDATE_IDENTIFICATION_NUMBER. Source authority: SRC-PRS-27A-LOOKUP-ADDITIONS plus the task-owner 26.10 release correction. Regenerate domains from release-matched seed evidence before carrying this skill to 27.01-maintenance or main (27.04).

### YES_NO

| Code | Business Label | Sources |
|---|---|---|
| N | No | SRC-ADE-C3520511E6, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| Y | Yes | SRC-ADE-C3520511E6, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |

### CE_PARSE_SOURCE_FIELD

| Code | Business Label | Sources |
|---|---|---|
| ACCNT_SERVICER_REF | Account servicer reference | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ADDENDA_TXT | Additional entry information | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE1 | Flexfield attribute1 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE10 | Flexfield attribute10 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE11 | Flexfield attribute11 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE12 | Flexfield attribute12 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE13 | Flexfield attribute13 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE14 | Flexfield attribute14 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE15 | Flexfield attribute15 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE2 | Flexfield attribute2 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE3 | Flexfield attribute3 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE4 | Flexfield attribute4 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE5 | Flexfield attribute5 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE6 | Flexfield attribute6 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE7 | Flexfield attribute7 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE8 | Flexfield attribute8 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE9 | Flexfield attribute9 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| CHECK_NUMBER | Check number | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| CLEARING_SYSTEM_REF | Clearing system reference | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| CONTRACT_ID | Contract ID | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| CUST_REFERENCE | Customer reference | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| END_TO_END_ID | End to end ID | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| INSTRUCTION_IDENTIFICATION | Instruction ID | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| MANDATE_ID | Mandate ID | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| PROP_REFERENCE | Proprietary reference | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| STRUCTURED_PAYMENT_REFERENCE | Structured payment reference | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| TRANSACTION_ID | Transaction ID | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |

### CE_PARSE_TARGET_FIELD

| Code | Business Label | Sources |
|---|---|---|
| ACCNT_SERVICER_REF | Account servicer reference | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ADDENDA_TXT | Additional entry information | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE1 | Flexfield attribute1 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE10 | Flexfield attribute10 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE11 | Flexfield attribute11 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE12 | Flexfield attribute12 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE13 | Flexfield attribute13 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE14 | Flexfield attribute14 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE15 | Flexfield attribute15 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE2 | Flexfield attribute2 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE3 | Flexfield attribute3 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE4 | Flexfield attribute4 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE5 | Flexfield attribute5 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE6 | Flexfield attribute6 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE7 | Flexfield attribute7 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE8 | Flexfield attribute8 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ATTRIBUTE9 | Flexfield attribute9 | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| CHECK_NUMBER | Check number | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| CLEARING_SYSTEM_REF | Clearing system reference | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| CONTRACT_IDENTIFICATION | Contract ID | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| CUSTOMER_REFERENCE | Customer reference | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| END_TO_END_ID | End to end ID | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| EXCHANGE_RATE | Exchange rate | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| EXCHANGE_RATE_DATE | Quotation date | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| INSTRUCTION_IDENTIFICATION | Instruction ID | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| MANDATE_ID | Mandate ID | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| ORIG_BANK_ACCOUNT_ID | Counterparty bank account | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| RECON_REFERENCE | Reconciliation reference | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| STRUCTURED_PAYMENT_REFERENCE | Structured payment reference | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| TRANSACTION_ID | Transaction ID | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| TRX_AMOUNT | Original amount | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| TRX_CURR_CODE | Original currency | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |
| VALUE_DATE | Value date | SRC-ADE-226B7A1BCB, SRC-ADE-3038B01AAA, SRC-ADE-21553298B1 |

## Application Resolution Boundary

The reviewed import hook resolves nonblank TrxCode by BankTransactionCodesVO.findByAltKey using TrxCodeTrxTypeAltKey, then maps the service-owned numeric identifier. It raises a transaction-code-not-defined error when the code is absent. This internal ADF mechanism is not a public read API or permission to call a write service. No public endpoint was verified. Read-only public preflight, if later independently qualified, is optional when the authoritative FSM fallback is available; successful zero/multiple matches remain data issues. Never automatically retry unavailable preflight. Blank-code import/export visibility remains unqualified because the service VO uses an inner join.

ATTRIBUTE1 through ATTRIBUTE15 are seeded source/target codes; their presence does not establish environment-specific flexfield meanings or values. Clarify material DFF requirements using current authorized configuration evidence. Source and target domains differ, including CUST_REFERENCE versus CUSTOMER_REFERENCE and CONTRACT_ID versus CONTRACT_IDENTIFICATION.
