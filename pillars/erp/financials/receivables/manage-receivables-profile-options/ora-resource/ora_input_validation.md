# Configured profile-value intake

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
| --- | --- | --- | --- | --- | --- |
| Configured value | Profile Option Code, Profile Level, Profile Value | Ask for missing fields together | Identify an existing definition and choose an eligible level and exact stored value | Each create | |
| Product scope | Product Name or exact application short name | Ask for the product if the target supports creation | Verify Product creation eligibility, then resolve the product to Core's exact application short name | Product | |
| User scope | Exact User Name | Ask for the username | Resolve the user and their create identity through Core | User | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
| --- | --- | --- | --- |
| Profile identity | Require the exact code and confirm Receivables task membership and one active definition. A name prefix or similar display name cannot identify the parent. | All creates | resolve_receivables_profile_definition |
| Profile Level | Require Site, Product, or User. Site accepts no product or user. Product accepts a product only. User accepts a username only. | All creates | |
| Profile Value | Require an explicit value, including an explicitly requested blank only if the target contract supports storing it. Respect the target length and any LOV, and preserve the selected stored code and exact text. An omitted value blocks creation. | All creates | |
| Unsupported operation | Stop requests that would create a definition, change level settings, replace an existing value, or delete an assignment. Explain the requested operation and its task scope. | All creates | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARPROF.INPUT | decision | 10 | validate_input | valid->ARPROF.DEFAULT;invalid->ARPROF.ERROR | none | stop | Validate create-only intent and the requested code, level, scope and value |
