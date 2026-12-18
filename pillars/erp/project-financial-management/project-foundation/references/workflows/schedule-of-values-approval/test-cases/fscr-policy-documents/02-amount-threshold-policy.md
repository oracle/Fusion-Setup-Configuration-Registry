# SOV policy: amount-based approval

Apply this policy only to schedule-of-values versions for project FSCR-SOV-001 whose schedule-of-values currency is USD.

Use the total schedule-of-values amount for the submitted version. Do not use its planned amount, contract amount, project-funded amount or a single line amount.

For a nonnegative total amount up to and including USD 100,000, send the version to the project's primary project manager for approval.

For a total amount greater than USD 100,000 and up to and including USD 250,000, send the version to the user whose exact username is fscr_sov_finance_reviewer.

For a total amount greater than USD 250,000, reject the version automatically.

All three rules have Medium priority and must have mutually exclusive amount conditions. No currency conversion is requested. Do not apply the USD thresholds to another currency.

Negative amounts, missing amounts, missing approvers, other projects and other currencies are outside this policy. Do not add an automatic-approval fallback for those cases. Obtain a separate business decision if a complete policy for them is required.

FSCR-SOV-001 and fscr_sov_finance_reviewer are test references. Resolve the project within its business unit and verify the exact approver username before generating the configuration.
