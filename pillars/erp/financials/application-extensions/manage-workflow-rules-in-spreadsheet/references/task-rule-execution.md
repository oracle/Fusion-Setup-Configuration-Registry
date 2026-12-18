# SRC task readiness graph

Run `scripts/rule_plan.py` to check the current SRC registry with the public
Run Book resolver and its current Markdown Task Nodes tables. This local adapter
does not compile registries, execute nodes, call Fusion or grant approval.
Rebuild after any source change; saved plans must match every source hash.

Start at the exact task's `start_node`. Read that node's source rules, evaluate
`applies_when`, and require its prerequisites to have passed. Apply only the
declared action for the selected stage, record evidence and follow exactly
`transitions[outcome]`. Unknown outcomes or missing prerequisites block the step.
Never infer graph order from headings or sequence alone.

Local validation, reference lookup, defaulting, dependency and design checks
return readiness to the owning SRC workflow. Live reads require that workflow's
identity, privilege, target and approval gates; this graph selects no alternate
execution route. Error nodes retain the blocker and safe next action. Terminals
return the stage result: `SRC.READY` is neither mutation approval nor ESS success.
