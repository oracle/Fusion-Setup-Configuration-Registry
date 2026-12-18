# Individual recommendation withdrawal: observed UI

This reference records observed UI semantics for offline interpretation only.
Live withdrawal is unsupported in this skill; the direct REST route has been
removed and Data Loader integration is deferred. These observations do not
authorize browser interaction, authentication, lookup or a withdrawal action.

Individual recommendation withdrawal uses the record reason catalog
`ORA_WLF_RECOM_REC_RSN`. Reason Code requires an explicit customer choice and must
start unselected. Additional Comments are optional unless a qualified current
configuration requires them. In the observed UI, Cancel leaves the record
unchanged; this skill provides no executable Withdraw action.

The standard record-catalog mappings below help interpret returned choices.
Offer only the current enabled/effective entries supplied by the active route;
do not force this list onto a tenant or exclude valid configured additions.

| Label | Code |
|---|---|
| Not Relevant | `ORA_NOT_RELEVANT` |
| Learner does not have access | `ORA_AUTO_WITHD_NO_ACCESS` |
| Learner has an existing engagement | `ORA_AUTO_WITHD_ENGMT_EXISTS` |
| Resource is not active. | `ORA_RESOURCE_INACTIVE` |
| Resource item is not being offered any more. | `ORA_RESOURCE_NOT_OFFERED` |

The profile-status catalog `ORA_WLF_RECOM_REASON_CODE` is separate. Its No longer
relevant and Other (`ORA_WLF_RECOM_RC_OTHER`) choices must not be substituted for
record-withdrawal choices. Never default to Other or another reason. A code name
containing AUTO does not replace the current UI/service applicability check.

## Offline reason and comment interpretation

1. For a local assessment, use supplied exact recommendation and record-reason
   evidence. Do not initiate live reads or submission from this reference.
2. Present those choices and ask: “Which withdrawal reason applies?” Leave the
   selection empty. Do not recommend, preselect or default any reason, even when
   only one remains. A batch-wide answer applies only to the exact rows the
   customer includes in that answer. Unanswered or invalid selections remain
   unresolved.
3. Bind the explicit code or unique label to the catalog fingerprint with
   `recommendation_withdrawal_reasons.intake`. The helper is local; it neither
   authenticates its input nor runs a lookup. Changed catalogs require review
   again. Record the selected code in each applicable business input row.
4. Use `recommendation_withdrawal_fields.comments_intake` to offer optional
   comments or **Leave comments blank**. Preserve provided text; omission sends no
   comments field. Retain the answer so it is not asked again. A qualified
   required-comments policy, when present, takes precedence.
5. Rebuild the exact eligible subset review. Reason/comment choices are separate
   from execution approval. Existing identity, New/Read, freshness, atomic
   protection and per-record independent readback requirements still apply.

Refresh current choices for each review. Do not add Other because a profile
flow offered it. The former reason-default arguments are retired.
