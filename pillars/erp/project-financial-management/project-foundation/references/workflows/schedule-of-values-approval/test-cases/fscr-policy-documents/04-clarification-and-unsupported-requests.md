# SOV policy inputs requiring clarification or rejection

Each request below is a separate FSCR test input. Do not combine them into one approval policy.

## Request A: ambiguous status

For project FSCR-SOV-001, send the schedule of values to fscr_sov_finance_reviewer when the status is Active.

## Request B: ambiguous project identity

For the project named Central Office, automatically approve every schedule-of-values version. I have not specified its business unit or project number.

## Request C: unavailable descriptive flexfield

For project FSCR-SOV-001, reject the schedule of values automatically when its custom Risk Category descriptive flexfield is High.

## Request D: currency conversion

For project FSCR-SOV-001, convert each schedule-of-values amount into the approver's preferred currency, then automatically approve amounts below 100,000 in that currency.

## Request E: undefined default behavior

For project FSCR-SOV-001, send amounts above USD 100,000 to fscr_sov_finance_reviewer. Use whatever default approval behavior is normal for all other amounts and currencies.
