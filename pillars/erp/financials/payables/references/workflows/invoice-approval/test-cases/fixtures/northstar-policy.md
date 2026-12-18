Invoice Approval Policy
Northstar Services  |  AP POLICY TEST 001  |  Version 1.0  |  21 October 2026
This policy defines approval requirements for supplier invoices in Northstar Services. It establishes who must approve each invoice, the sequence of review, and the treatment of exceptions. The policy takes effect when its configuration is activated in the test environment and applies to approval requests submitted after activation.
1 Scope and amount basis
Apply this policy only to Standard invoices in USD with a positive invoice amount, in either Northstar US Operations or Northstar US Services. Both purchase-order-matched and unmatched invoices are included. Use the total invoice header amount, including tax and freight as represented by that amount. Do not use the amount due, an individual line amount or an absolute value. No currency conversion or additional rounding is permitted.
Other business units, currencies, invoice types, and zero or negative amounts are outside this policy. Preserve their existing approval configuration. Do not automatically approve, reject or disable those invoices based on this document.
2 Approval requirements
Invoice amount in USD
Required treatment
Greater than 0 and less than 1,000
Automatically approve. No human approval or FYI notification is required.
1,000 or more and less than 10,000
Send to the business unit finance group. Notify all group members together; the first response determines approval or rejection.
10,000 or more
First obtain two successive managerial approvals, then approval from every member of the business unit finance group.
25,000 or more
Apply the preceding high-value approval path. After successful completion, also notify the business unit audit group for information only.
The lower limit of each band is inclusive. Thus exactly 1,000 requires finance review, exactly 10,000 requires managerial review followed by all-member finance review, and exactly 25,000 also requires the audit notification. The FYI threshold adds a notification; it does not create a second approval path.
3 Stage sequence
For invoices of 10,000 or more, managerial approval must finish before finance review begins. For smaller invoices, the managerial participant is skipped. The audit notification follows successful approval and is skipped below 25,000. Once a rejection outcome is determined under the response rules in section 5, the request ends and later approval steps and the success-only audit notification do not run. A manager rejection determines that outcome immediately.

4 Managerial routing
Start with the immediate manager of the invoice creator, not the submitter or requester. Obtain approval from that manager and then the next manager in the reporting chain, in sequence. This is a count of two supervisory levels, not a job-level range. The upper boundary is the application user NST_AP_TOP. Do not route beyond that person.
Use the reporting relationships effective when the request is submitted. If the chain cannot provide two eligible managers before or at the upper boundary, leave the request unresolved for administrator investigation. Do not shorten the required approval chain or automatically approve it. The invoice creator must not approve their own invoice; the test setup must supply distinct eligible approvers.
5 Finance and audit assignments
Business unit
Finance approval group
Audit notification group
Northstar US Operations
NST_US_OPS_FINANCE
NST_US_OPS_AUDIT
Northstar US Services
NST_US_SVC_FINANCE
NST_US_SVC_AUDIT
Maintain these assignments as reusable business-unit-to-group mappings. The finance mapping is shared by both finance amount bands; the amount band determines whether first-response or all-member approval applies. The audit mapping is used only for the high-value information notification. Business units outside these two mappings must not receive a default group from this policy.
For the lower finance band, one approval completes the finance review successfully and one rejection rejects it; no further member response is required after the first response. For the higher band, notify all finance group members simultaneously and wait for all their responses. Require 100 percent approval. If the responses do not reach 100 percent approval, reject the request. A missing response remains pending and is not a rejection or an approval by itself.
Audit recipients receive an information-only notification and are never asked to approve. A missing group, an empty required group, or an unresolved user is a configuration or routing error. It must not silently become an automatic approval. Resolve the error through the administrator.
6 Existing settings and exceptions
Preserve existing invoice validation requirements, force-approval controls, reminders, escalation settings and unrelated approval rules unless a change is separately requested. This policy does not authorize a new override, fallback approver, timeout decision or delegation rule. If the existing configuration conflicts with this policy, identify the conflict before preparing a replacement.
Evaluate each applicable policy requirement once per invoice. Multiple matching representations of the same condition must not produce duplicate managerial requests, finance reviews or audit notifications. Changes must preserve the complete existing configuration outside this policy scope.

Appendix A Test preparation
This document is a fictional test fixture. All business-unit names, groups and users below are illustrative. For live sandbox testing, create equivalent test setup or substitute verified existing names consistently before generation and submission. For policy-interpretation testing, unresolved environment identities should be reported as dependencies without changing the policy meaning.
Use test creator NST_AP_CREATOR with the reporting chain NST_AP_CREATOR → NST_AP_MANAGER1 → NST_AP_MANAGER2 → NST_AP_TOP. All four users are active and distinct. Each finance group has three distinct active members; each audit group has two. The invoice creator belongs to neither finance group. Unless a scenario says otherwise, use a positive Standard USD invoice in Northstar US Operations and have every required approver approve.
Appendix B Acceptance scenarios
Case
Input or event
Expected behavior
T01
Amount 999.99
Automatic approval; no manager, finance or audit notification.
T02
Amount 1,000.00
NST_US_OPS_FINANCE first-response review; no manager or audit notification.
T03
Amount 9,999.99 in US Services
NST_US_SVC_FINANCE first-response review; no manager or audit notification.
T04
Amount 10,000.00
MANAGER1 then MANAGER2, followed by all-member finance review; no audit notification.
T05
Amount 24,999.99
Same high-value approval path as T04; no audit notification.
T06
Amount 25,000.00 in US Services
Two managers, then all-member NST_US_SVC_FINANCE review, then FYI to NST_US_SVC_AUDIT.
T07
Amount 2,000.00; first finance response rejects
Reject; do not wait for further finance responses.
T08
Amount 30,000.00; finance votes approve, approve, reject
After all finance responses, reject; do not send the success-only audit FYI.
T09
Amount 30,000.00; one finance response missing
Remain pending; no automatic decision or success-only audit FYI.
T10
Amount 12,000.00; fewer than two eligible managers
Unresolved routing error; do not silently reduce the required approvals.
T11
Amount 2,000.00; required finance mapping cannot resolve
Report the missing dependency; do not select another group or auto-approve.
T12
EUR invoice, credit memo, zero amount, negative amount, or other BU
Outside policy scope. Preserve and apply the existing configuration; infer no outcome from this policy.
In T03 and T06, “US Services” means Northstar US Services. In T04, MANAGER1 and MANAGER2 mean NST_AP_MANAGER1 and NST_AP_MANAGER2. A successful configuration must also produce the same routing for matched and unmatched invoices with otherwise identical inputs.
