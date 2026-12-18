# Statement cycle reference lookups

Use the approved same-task current export as evidence in the selected project.
Resolve a cycle by Name and an interval by IntervalName. For a cycle date,
match its parent, target business unit and statement date together. Treat zero
matches as absence from the examined scope and more than one as ambiguous.
Use the target offering's approved business-unit evidence for a new unit
that is absent from the schedule. An existing date's unit name proves the unit
occurred on that row at the time of export.

The seed marks FsmOrganizationId as internal. A source environment's numeric
organization ID cannot resolve a target business unit. The read-only BICC and
BOSS projection names do not establish FSM serialization or an update endpoint.
No live lookup method is declared by this planning skill.

The StatementCycleServiceAM import hook obtains the enterprise from the current tenant or session and looks up each nonblank BuName using BuAltKeyByName (Name, EnterpriseId). When a row is returned it writes BusinessUnitId into the date's OrgId. No explicit missing-unit error occurs at this call site. The helper or subsequent import may fail or behave differently; never treat no returned row as a verified reference. A reviewed source export contained one interval whose spelling differed only in case. Preserve this evidence and verify case handling independently before changing an interval.
