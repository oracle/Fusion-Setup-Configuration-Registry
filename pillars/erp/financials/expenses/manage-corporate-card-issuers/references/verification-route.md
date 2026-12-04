# Independent issuer readback

Use the task-selected shared REST client, standard Fusion scope, GET only.
The current Oracle [Hub Organizations reference](https://docs.oracle.com/en/cloud/saas/sales/faaps/op-huborganizations-get.html) documents organization and address reads. Reviewed 2026-10-28; the versioned 26D URL was inaccessible, so release-specific compatibility remains subject to the target response.

Read `/crmRestApi/resources/11.13.18.05/hubOrganizations` with `q=PartyNumber='<escaped exact number>'`, `onlyData=true`, `limit=100`, `offset=0`, and `expand=Address,UsageAssignment`. Follow pagination; never treat a truncated or unauthorized result as absence. Quote single quotes in identifiers using the documented Fusion filter convention. Do not use a duplicate-search POST.

Require exactly one matching organization. Compare OrganizationName, PartyNumber and Status. Within Address require one matching AddressNumber (the site number), PartySiteName, Country, Address1 through Address4, City, State, Province and PostalCode. Within UsageAssignment require CREDIT_CARD_PROVIDER. Ambiguous, missing, masked, inaccessible or incomplete fields remain unverified; do not claim success from HTTP status alone. No create/update/delete REST route is selected.

Before creation, a zero-match lookup establishes absence only within authorized visibility. If the user explicitly waives this duplicate check, record the waiver and do not label absence verified. After creation, readback remains required. A fresh FSM export separately checks preservation of the complete baseline; the export query filters by company-account association and can omit a new issuer.

If exact PartyNumber readback is empty, use the same documented GET with `q=OrganizationName='<escaped exact name>'` to check for an auto-numbered party. Zero results remain scoped to authorized visibility. A name-only match does not satisfy the requested party/site identifiers. Stop recovery and inspect any partial state before requesting another import approval.

Normalize reviewed core responses into the complete paginated collections in issuer-evidence-contract.md. Include nested address and usage pagination explicitly. Execute scripts/check_issuer_readiness.py verify with the exact candidate and fresh after-export; it binds hashes, compares independent target values, reports each target's state and checks baseline preservation separately. It never creates a missing issuer or retries an import.
