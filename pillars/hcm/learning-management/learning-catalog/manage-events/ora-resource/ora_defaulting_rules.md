# Events Defaulting Rules

Defaults are row-scoped and never make an incomplete Draft activation-ready.
Draft does not waive required activities or their schedule. Apply the
[create contract](../references/create-contract.md) to distinguish server
defaults from caller-supplied fields.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Event number | Automatically generated | Ordinary event create or copy target omits a number | No; preserve an explicitly supplied integration number. Never ask the user to supply a number or separately authorize generation. Use verified Fusion generation when supported; otherwise use scripts/validate_create_contract.py --generate-number once during preparation, retain its ASCII alphanumeric result across retries, and validate exact live uniqueness before approval. Follow the Event number character rule in references/create-contract.md; never generate separators or special characters | resolve_event_identity |
| Visibility | Public | Create omits visibility | No; preserve an explicit visibility choice, resolve the live Public value, and show the default in the existing creation preview | |
| Lifecycle intent | Draft | A create row has no explicit supported lifecycle intent | No; preserve an explicit activation request and apply its stricter gates | |
| learningItemStatus | ORA_DRAFT | A create row follows Draft-first behavior | No; send ORA_DRAFT explicitly after live-value validation | resolve_event_lifecycle_values |
| learningItemType | ORA_WEBINAR or ORA_IN_PERSON | Resolve the user's explicit Webinar or In-person delivery choice against current enabled lookup values; never copy the generic ORA_EVENT Describe default | Conflicting choices require correction; an absent delivery choice remains unresolved | |
| Activation behavior | Separate approved operation | Every create or update | No | |
| Course linkage | Standalone | The row explicitly states that no course linkage is required | No; never discard or invent a supplied course | |
| Omitted optional mutation fields | Preserve current value or omit from create payload | A field is optional and the user did not request a change | No; never copy a sample or read-only response value into the write | |
| Parent schedule | Derived by Fusion from ordered activities | Create | No; retain business intent in activity startDate, endDate and timezone, never send parent schedule fields | |
| Activity identifiers | Supplied by the server | Activity create | No; omit activityId and activityNumber and retain returned identifiers | |
| Activity status | Server defaults an omitted status to ORA_ACTIVE in the inspected source | Activity create | No; preserve an explicit operation-valid status and disclose that child status does not activate the Draft parent | |

## No-Default Rules

| Field or Decision | Why No Default Is Allowed |
|---|---|
| Catalog Administration Profile (CAP) | Offer the default first and resolve it through the CAP owner after acceptance. Ask for a name or number only when the user chooses another profile. Preserve prior choices; absence alone does not authorize default selection |
| Event title | Preserve a user-supplied title or an explicitly approved title proposal; request it only when missing |
| Activity dates, times, and time zone | An inferred window can create conflicts or learner impact |
| Capacity, waitlist, and enrollment behavior | Defaults could change learner access or overbook a resource |
| Instructor, classroom, supplier, webinar account, or ad hoc resource | Every resource reference needs exact request-specific evidence |
| Lifecycle target, cancel reason, close reason, or closed-activity status | Enabled values and transitions are target- and state-specific |
| DFF context segments | Only live target metadata can define portable segment contracts |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EVT.APPLY_DEFAULTS | decision | 4 | apply_default | applied->EVT.ENFORCE_DESIGN;preserved->EVT.ENFORCE_DESIGN;blocked->EVT.HANDLE_ERROR | EVT.RESOLVE_REFERENCE | stop | A validated row omits only a documented safe default |
