# Learning catalog structure advisor

Use this read-only advisor when the user asks how to structure a Learning
catalog, convert an existing training catalog, or model self-paced,
instructor-led or blended learning. It produces a design recommendation; it
does not create catalog objects or expand current delivery coverage.

## Minimum intake

Collect together, using prior project answers when available:

- Delivery mode: self-paced, instructor-led or blended.
- Whether scheduled deliveries recur as equivalent learner choices.
- Number of components that need independent tracking and completion.
- Whether those components must be completed in order.
- Desired completion outcome and any prerequisite relationships.

Do not ask for taxonomy codes. Explain assumptions and allow the user to revise
the model. Run `scripts/catalog_structure_advisor.py` with the normalized first
four values, then add the user-provided completion outcome to the readable
recommendation.

## Modeling guidance

| Pattern | Recommended design |
|---|---|
| One self-paced component | One Self-Paced Learning item. |
| Multiple independently tracked self-paced components | One Learning Path containing separate Self-Paced Learning items. |
| One-time instructor-led delivery | One Event. |
| Recurring equivalent instructor-led deliveries | One Course with Events as delivery choices. |
| Blended program | One Learning Path containing self-paced items and a Course whose Events provide scheduled choices. |

The recommendation includes the hierarchy, completion assumptions, current
delivery status and the subset that can be prepared now. Under the current
[delivery coverage](../../learning-management-common/references/delivery-coverage.md), Self-Paced Learning
and Courses, Events and Learning Paths are Available. Route each selected object
to its task for operation-specific readiness checks. The advisor always returns
`executionReady: false` and `executable: false`: `planningReady` and
`availableExecutionScope` describe release scope, not live authorization.

For compact designs, show a Mermaid hierarchy when it makes the parent/child
relationships easier to review. Use synthetic labels unless the user supplied
real business names. Persist the agreed design decision in the project, but do
not persist source rosters or binary content.
