# Manage Interest Tiers Defaulting Rules

SME-IT-C4/C6 confirms no assumed FSM omission defaults for Status, AgingType, SetCode, Type, Language or SourceLang. Create requires explicit business fields and detail lines. SME-IT-C5 preservation of omitted existing rows is confirmed, and is separate from unresolved blank-cell behavior. UI defaults and entity validation side effects are not import omission defaults.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Status | TBD for FSM; Interest Tiers UI VO has I | FSM import defaulting unresolved | No automatic override | |
| AgingType | TBD for FSM; Interest Tiers UI VO has INTTIER | FSM import defaulting unresolved | No automatic override | |
| SetCode / SetId | TBD for FSM; UI VO uses hidden SetId0 and filters SetId0 | FSM set suppliedness and eligibility unresolved | No automatic override; never inject hidden SetId into CSV | |
| Empty child collection | No task default: SME-IT-C4 requires explicit detail lines on create. Captured header validateEntity may synthesize CURRENT/PAST when iterator has no next row | Create without detail lines is blocked. SME-IT-C5 confirms preservation of existing omitted rows on update; actual blank/empty serialization behavior TBD | Never synthesize generic aging rows as an Interest Tier default | |
| SourceLang, Language, DFF and audit fields | TBD for translations and DFFs; audit is system-owned and excluded, not a caller default | All translation mutation contracts including SourceLang/both headings are unresolved under C7, with no override until lifecycle confirmation. Participation/default/propagation and DFF context behavior unresolved; audit excluded under SME-IT-C3 | No invented value, copying or automatic clear | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| IT.DEFAULTS | step | 40 | apply_default | qualified->IT.DESIGN;unresolved->RETURN_ISSUES | IT.DEPENDENCIES | stop | Default or omission behavior relevant; no FSM default currently qualified |

Sources: SME-IT-C1–C7: product SME confirmed the bounded C1–C7 review with “confirm all”; unresolved clauses remain unresolved.  SRC-CODE-INTEREST-TIERS-UI-VO: AgingBucketUIVO.xml filter42, distinct EntityUsage74, Status default111, AgingType default132, SetId default268; SRC-CODE-AGING-HEADER-EOIMPL: AgingBucketsEOImpl.java validateEntity973–1001. UI uses receivables.penaltyChargeSetup.interestTiers.model.entity.AgingBucketsEO; FSM uses collections.aging.model.entity.AgingBucketsEO. These are distinct components. Exact capture revisions and internal source locations are retained in the external SourceRegister.
