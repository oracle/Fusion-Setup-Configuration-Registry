"""Events task identity and rule messages; no session dependencies."""
TASK = 'CUSTOM_EVENTS'
SKILL = 'pillars/hcm/learning-management/learning-catalog/manage-events/SKILL.md'
MESSAGES = {
    'ora_input_validation.md': 'Event definition, captured rows, actions, descriptions and dates validated.',
    'ora_dependency_readiness.md': 'Applicable access, CAP, registration and business dependencies passed.',
    'ora_reference_lookups.md': 'Applicable identities, references and child eligibility resolved.',
    'ora_defaulting_rules.md': 'Explicit proposed values match captured input; no silent defaults applied.',
    'ora_design_enforcement.md': 'Applicable Event design, impact, lifecycle and exact input checks passed.',
    'ora_error_handling.md': 'One live approval and no-replay recovery contract selected.',
}
