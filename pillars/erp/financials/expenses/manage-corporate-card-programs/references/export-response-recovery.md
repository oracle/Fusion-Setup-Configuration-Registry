# External input boundary

This offline skill requires a supplied blank template and completed, unfiltered,
sanitized baseline. It does not obtain these files or recover failed exports.
If either input is absent, malformed, has different headers, or has incompatible
task/environment/release metadata, stop and return the input requirement.

The caller supplies acquisition provenance and the expected environment identity.
The helper compares embedded metadata and detects duplicates only in the supplied
baseline; it does not establish current server state, freshness or privileges.

Any export acquisition or recovery belongs to a separately selected supported
workflow outside this skill. Its client, authentication, response parsing,
receipts, approval, redaction and polling must be qualified by that workflow.
No particular shared-client patch or environment-specific workaround is a
prerequisite for running this offline helper. If a later workflow lacks those
capabilities, report that workflow's gap without changing offline readiness.
