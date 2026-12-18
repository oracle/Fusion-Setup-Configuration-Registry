# Specialization section status

`activitySectionStatus` is the section learning-item lifecycle status. It is
separate from the parent path status, learner assignment status, completion
requirements and completion-access prerequisites.

The reviewed creation behavior initializes specialization sections to
`ORA_ACTIVE`. Use the mapping below with current target metadata and lookup
validation; this guidance does not require access to private source repositories.
Source inspection alone does not certify a target deployment.

## Creation mapping and verification

For a new specialization section, emit `activitySectionStatus=ORA_ACTIVE` in
the registered section component. Keep an explicitly Draft parent at
`learningItemStatus=ORA_DRAFT`. Active section status does not replace or
remove completion/access dependencies and does not authorize parent activation.

Before final approval, use the declared Core REST FSCM common lookup route:
`commonLookupsLOV` with `LookupTypeFinder;LookupType=ORA_WLF_LI_STATUS`, complete
paging, and `commonLookups/ORA_WLF_LI_STATUS/child/lookupCodes/ORA_ACTIVE`.
Require exact membership, EnabledFlag and current active dates. Verify current
Describe and loader fields, then include this field in captured-record checks
and post-load section readback. Do not infer that every value in the general
learning-item lookup is a supported new-section state.

The live metadata's mandatory/inputRequired declaration does not establish
absence of a server default. Source establishes the intended default; explicit
serialization avoids relying on omission behavior through Data Loader. No
registration edit, relaxed mandatory flag, direct REST write or bypass of load
approval is required for this mapping.
