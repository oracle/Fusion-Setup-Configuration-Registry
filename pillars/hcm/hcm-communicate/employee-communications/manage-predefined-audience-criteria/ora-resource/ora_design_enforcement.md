# Design Enforcement

Apply the parent design review to the selected Employee Communications requirements. Preserve row-specific findings and missing expected-versus-actual evidence. Require the correct product usage without treating all parent criteria as suitable for every Communicate audience. Review the consumer's primary-assignment and employee/contingent-worker filters when assessing the intended audience. A successful import does not prove audience membership or campaign delivery.

Parent contract: [Design Enforcement](../../../../benefits-configuration/benefits-eligibility/eligibility-profiles/ora-resource/ora_design_enforcement.md). Load it for this node; the child overrides above take precedence.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| COMM_ELIG.DESIGN | decision | 4 | design_enforcement | passed->COMM_ELIG.GATE;blocked->COMM_ELIG.FAILED | COMM_ELIG.LOOKUPS | stop | Before displaying the immutable preview and design review. |
