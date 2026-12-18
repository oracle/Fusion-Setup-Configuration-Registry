# Instructor availability API qualification

Use the Instructor owner's existing read route and Core transport/authentication.
Refresh Describe on the selected target before using a finder. HTTP 200 alone
does not establish availability. Match the exact selected instructor number and
ID, validate status, and retain the returned availability code and meaning.

## Exact proposed schedule, before creation

The existing `event_resources.availability_parameters` and
`instructor_availability` implementation uses:

```http
GET /hcmRestApi/resources/11.13.18.05/learningInstructors
Accept: application/json
REST-Framework-Version: 9
```

Query parameters (pass separately to Core so values are URL-encoded):

```text
finder=findByWord;SearchTerms=Meg,activityDate=2026-11-11,activityEndDate=2026-11-11,activityStartTime=10:00 AM,activityEndTime=10:30 AM,activityTimeZone=Asia/Kolkata
offset=0
limit=100
```

SearchTerms is an optional search filter, not an exact identity selection.
Follow complete pagination and match the selected number/ID. Generate the
dates/times from the exact proposed activity using the shared helper; the above
values are an example, never defaults. Preserve offset-aware minute precision,
AM/PM finder clock formatting, end date and IANA timezone.

Only `ORA_BOOKING_AVAILABLE` satisfies the current availability gate.
`ORA_BOOKING_NOTAVAILABLE` blocks that proposed window; `ORA_BOOKING_UNDEFINED`,
missing/ambiguous records and API failures leave availability unverified.

## Status-only activation preserves saved instructor assignments

As of skill version 1.17.1, status-only activation does not revalidate instructor
booking availability when a fresh activation snapshot confirms the complete
saved graph and unchanged schedules, timezones and instructor assignments.
Instructor identity, person eligibility and Active status are still checked.
The schedule observation records `status=not_revalidated`, `availability=null`
and "Not revalidated: saved-booking exclusion unavailable." This is not an
Available result. Other activation gates and Fusion server validation remain.
Creation, activity additions and schedule/resource changes still require their
applicable availability checks; failures or Undefined do not satisfy them.

## Existing booking changes require qualified own-booking exclusion

An explicit schedule request may include the instructor's booking for the same
persisted activity. It cannot independently distinguish that booking from a
competing booking. Do not interpret it as proof of a competing conflict or of
availability for the same saved activity.
The current persisted activityNumber-only path remains blocked on previously observed target with
HTTP500. Server logs locate a JboException in
LearningInstructorsVOImpl.findLeanringItemByLearningItemNumber; its nested cause
remains unavailable.

Fresh previously observed target Describe advertises `currentActivityLearningItemId` on findByWord
and `pCurrentActivityLearningItemIdVC` / `pInputStartAndEndTimeForCalc` on RowFinder.
Their presence does not qualify their semantics. Before using another route,
verify its UI/backend contract, resolve the actual underlying learning-item ID
through a supported owner read, and verify unchanged-own-booking and real-conflict
cases. Never assume the REST child activityId is the underlying learningItemId
or derive IDs arithmetically. No additional route is approved by this note.

Backend source inspection shows `currentActivityLearningItemId` controls the
current-activity booking attribute used for ordering/inclusion; it does not
set the `pInputActivityId` bind used to exclude a booking from availability.
Do not treat it as an exclusion parameter. The activityId-only branch also
requires a saved learning-item lookup. Supported activity translation reads
resolved Act 1 and Act 2 to learning-item IDs 300100668844605 and
300100668844611 respectively; ID-only availability requests both returned
HTTP 500 on previously observed target. Changing from activityNumber to activityId is therefore
not a qualified workaround.

## UI schedule lookup verified on 8 November 2026

The separate activity fragment chain was successfully read:

`ui/self/fragments/oj-hcm-learn-manage-item-activities/chains/fetchInstructorAvailabilityLovActionChain.js`

File revision `453409696c20ad8e6da1e17e11370494353b158a` in the
Main-HCM-Learning main index (7 November 2026). Lines 27–40 derive the dates,
clock times and timezone from the transient activity payload and build the
same schedule-based `findByWord` request documented above. Lines 42–50 add
optional search terms and call `learningInstructors/getall_learningInstructors`.
The chain sends neither activityId nor activityNumber nor
currentActivityLearningItemId. Lines 56–64 filter active/selected inactive
and parent-qualified instructors; they do not calculate booking conflicts.

This confirms the client schedule contract, but supplies no saved-activity
self-exclusion alternative. Deployed previously observed target correspondence is unverified.
The lookup limitation remains unresolved. The status-only activation policy
above avoids making that lookup a mandatory instructor gate for unchanged
assignments; it does not repair the API or assert availability. Creation of
OLC574092 is complete; no activation is implied by this reference.

## UI advanced search is not a schedule qualification by itself

The inspected Event activity picker calls:

```http
POST /hcmRestApi/resources/11.13.18.05/learningInstructors/action/findByAdvancedSearchQuery
Content-Type: application/vnd.oracle.adf.action+json
```

It is a read-only search action despite the POST method. It returns requested
instructorAvailability and instructorAvailabilityMeaning display fields. Without
schedule context it returned ORA_BOOKING_UNDEFINED / Undefined on previously observed target. Do not
replace availability validation with this successful identity search. Adding
schedule finder facets requires separate contract qualification; do not invent
the finders object shape or scope.

## Availability result limits

Use the server result for the exact proposed window. Do not assume back-to-back
slots are available or invent a minimum buffer. Identity search without schedule
context does not establish availability; persisted own-booking exclusion requires
its separately supported contract.
