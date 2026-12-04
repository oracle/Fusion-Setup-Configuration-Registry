# Native spread-curve current eligibility ownership

Source basis: bounded `ade codesearch` reads of indexed FPH development source,
2026-11-10. These are implementation-source findings; the tenant's exact deployed
branch and end-day behavior were not verified by this source review.

The owning migration application module is:

```text
/fusionapps/prj/components/projectsFinancials/foundation/resources/setupService/src/oracle/apps/projects/foundation/resources/setupService/resourceClassService/applicationModule/ResourceClassServiceAM.xml
```

Lines 41–42 bind its `SpreadCurve` view to
`oracle.apps.projects.control.setup.publicView.SpreadCurvePVO`.
In `ResourceClassServiceAMImpl.java` in the same directory, lines 301–306 resolve
the supplied native spread name using `MigratorHelper.findByAltKey` with
`SpreadCurveNameAltKey`, then map the resolved `SpreadCurveId`. Unresolved names
append an attribute error token at 309–313. Lines 375–376 collect
`PJF:::PJF_INVAL_ATTR_NAME`; line 379 removes the invalid class-default group
from migration XML. This establishes a native validation/error route, not a
fallback reference assignment or permission to retry a rejected group.

The native resolver view is:

```text
/fusionapps/prj/components/projectsFinancials/control/setup/publicView/src/oracle/apps/projects/control/setup/publicView/SpreadCurvePVO.xml
```

Line 32 declares:

```sql
sysdate between SpreadCurvePEO.start_date and nvl(SpreadCurvePEO.end_date,sysdate)
```

The UI view is:

```text
/fusionapps/prj/components/projectsFinancials/foundation/resources/protectedUiModel/src/oracle/apps/projects/foundation/resources/protectedUiModel/view/ResClassSpreadCurveVO.xml
```

Line 62 uses `TRUNC(SYSDATE) BETWEEN SpreadCurvePEO.START_DATE AND
NVL(SpreadCurvePEO.END_DATE,SYSDATE)`. The import's untruncated clock can differ
from the UI on an end date at midnight. This potential boundary discrepancy is
source-derived and not live tested; no end-day parity claim is permitted.

For a changed spread, local preparation always checks complete authorized export
shape, exact unique identity, valid date syntax and start not after end. A supplied
qualified application date is retained and checked inclusively; malformed or
out-of-range supplied values block. No supplied date means
`currentEligibility: deferred_to_fusion` and status
`locally_prepared_pending_native_validation`. This assigns current eligibility
to the existing native resolver; it does not turn that check into a local pass.
The workstation clock, HTTP Date and export ProcessDate are not substitutions.
An already matching assignment remains a preserving no-op, including an inactive
current curve; malformed explicit date input is still rejected.

For multiple assignments, apply these checks separately to each class using the
same qualified date if supplied. The native migration service iterates class
groups (`rsElement`, lines 266 onward), resolves each group's spread and removes
invalid groups (379). Other valid groups can proceed. This supports multiple
changed groups in one artifact, without an atomic batch guarantee. Validate every
request entry before local preparation, omit no-op groups from the import and
independently read back the entire baseline. A class's inactive current curve
exception cannot authorize assignment of that curve to another class.

The proposal proceeds only through the existing Core Data Loader immutable preview
and exact approval. Approval is not eligibility proof. Native process acceptance,
terminal validation/logs and independent complete preservation readback are
separate. Retain any rejection; do not blindly resubmit or compensate. Registry
readiness means the preparation/handoff graph is complete, not that native
current eligibility has already passed.
