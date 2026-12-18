# Workforce readiness for Learning

Use this check during broad Learning setup intake before asking whether Global
Human Resources is implemented. It is a read-only assertion, not a workforce
setup operation and not proof that every Learning persona has the required
security.

## Provider boundary

Select an existing workforce provider through the implementation workflow. The
provider must establish the target, signed-in identity, current effective-date
criteria, active-worker semantics and complete pagination or authoritative
aggregate-count semantics. Do not guess a REST route or count only the first
page.

Request aggregate counts for these mutually exclusive active worker types:

- Employees
- Contingent workers
- Nonworkers

Pass only a normalized evidence object to the offering helper
`../../scripts/workforce_readiness.py`. Do not persist names, person numbers, emails,
assignments or raw worker responses in Learning project artifacts. The summary
retains the safe environment reference, provider, observation time and counts.

## Interpretation

| Result | Customer-facing statement | Effect |
|---|---|---|
| `detected` | Workforce foundation detected, followed by the three aggregate counts. | Continue with Learning-specific readiness. |
| `not_detected` | No active workers were returned by a complete check. | Verify workforce population and effective dates before dependent Learning work. |
| `unverified` | Workforce readiness could not be verified. | Identify access, transport or incomplete-pagination evidence; do not ask the user to guess whether Global HR is implemented. |

A nonzero total supports the offering-level readiness assertion only. Each
instructor still requires a fresh exact worker lookup. If no accessible worker
matches an intended instructor, preserve that instructor row and hand worker
creation to the owning workforce workflow when one is available. Learning
Resources must not create a worker as an implicit prerequisite, and one missing
worker must not block independent classroom or supplier rows.
