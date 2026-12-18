# SOV policy: primary project manager approval

For schedule-of-values versions belonging to project FSCR-SOV-001, apply the following approval policy.

If the submitter's username differs from the project's primary project manager's username, send the version to that primary project manager for approval.

If the submitter's username equals the project's primary project manager's username, approve the version automatically. This is an explicit automatic-approval rule; it does not allow the submitter to perform human self-approval.

Both rules have Medium priority. The rules apply only to the submitted schedule-of-values version for this project. They must not select a manager from another project or apply to another version merely because its project is the same.

If the primary project manager's username or the submitter's username is missing, do not interpret the missing value as equality or inequality. Report that this case is not covered and obtain a business decision before deploying the policy.

FSCR-SOV-001 is a test project reference. Resolve it to exactly one project in the intended business unit before generating the configuration.
