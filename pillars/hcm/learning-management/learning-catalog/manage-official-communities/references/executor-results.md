# Exact executor result retrieval

This pillar-local read-only route extends parent verification after a successful
approved load. It never initiates or retries a load. Bind the retained preview,
active project/Run Book, environment, immutable archive digest and accepted
request/content IDs before reading. Use the existing core loader client and
status helper to resolve exactly one successful data set for the receipt.

Read its `dataSetObjects` child with the shared paginating GET client. Retain
only the exact single parent logical row for this parent-only artifact; require
successful status, matching data-set identity and a nonempty surrogate key.
Missing keys or ambiguous rows are a provider capability blocker. Never replace
missing executor keys with title or most-recent-object matching. Resolve the
returned key's business meaning from registration/source evidence before parent
readback; never assume a numeric key is a learningItemId.

Source evidence (ADE jkaribee_v2, reviewed 2026-10-05):
`dataLoader/restModel/adfmsrc/oracle/apps/hcm/common/dataLoader/restModel/hdlui/applicationModule/rest/r131805/DataLoaderUIAM_DataSetItemsVOResources.xml`
exposes read-only `dataSetObjects`, backed by `AllLogicalObjectsVO`.
`restModel/hdlui/view/AllLogicalObjectsVO.xml` selects logical-line
`key_surrogate_id` as `SurrogateId` and includes `LogicalLineId`, `DataSetId`,
`ValidatedLoadedStatus`, `TopDiscriminatorName`, `ChildDiscriminatorName`.
`DataSetAllObjectsVO` is message-oriented; the core helper deliberately requests
only error messages, so it is not the successful-row identity adapter.

Known source concern: DataLoaderAMImpl.java lines 11490–11596 comments out calls
that persist REST response creation keys. Live rows must establish availability;
source capability alone is not evidence that a particular load retained its key.

## Live acceptance and backend handoff

the registration test environment request 451525 has exactly one correlated `dataSetObjects` row with
`ValidatedLoadedStatus=LOADED_SUCCESS` and `SurrogateId=null`. This confirms
that successful-row retrieval works, but does not supply business identity.
The adapter returns a durable blocker without guessing an ID.

The backend owner must persist the REST response identity against its exact
logical line, then expose it through the successful-row contract. Do not simply
uncomment creation-key-map calls: the current `getFirstRestIdField` chooses the
first JSON property ending in `Id`, which is not a safe registered-key mapping.
Resolve the registered response key explicitly; preserve its string/number type
and distinguish a REST lookup number from the numeric learningItemId. Bind
batch parts to logical lines; preserve per-row success/failure and transaction
semantics. Test missing/ambiguous keys, unrelated Id fields, child arrays, partial
batch failure and retry/idempotency before enabling persistence. Existing loads
need retained response evidence for recovery; no new create is authorized.

No ADE backend code is changed by this pillar-local adapter.
