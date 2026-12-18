# Events read performance and runtime prerequisites

Schema construction never holds the reader's HTTP lock: Core dispatches parallel
attribute readers, which otherwise deadlock waiting for that same lock. The
Events phase cache coordinates one collector per key, collects and waits outside
its cache lock, wakes pending callers on invalidation and rejects stale results.
Reader locking covers individual HTTP/authentication operations and budgets only.
The same rules apply to Event and audience schemas. Phase replacement retires the
old cache; authentication refresh invalidates pending results before reuse.

Events reads use `event_read_client.EventReadClient` through the Events branch
of `FoundationReads`. All other Catalog readers keep their existing subprocess
route. Core still owns OAuth, enrolled-origin enforcement, TLS, redirects and
HTTP I/O. This adapter exposes GET only and preserves the existing resource
allowlist, 100-read budget, pagination and request timeouts. It never submits
or replays an Event, attachment or Data Loader mutation.

After verifying identity, call `begin_event_phase(name, principal,
request=request, evidence=identity_evidence)` on the reader. Standard preflight
and the session runner's pre-submit step do this automatically. Metadata,
lookups and parsed Event/audience schemas can be reused within that reader's
phase, for at most 15 minutes. Values are defensively copied. A new phase,
changed target/principal or OAuth renewal invalidates reuse. Renewed identity
and roles must match before a recovered GET can proceed. Unresolved
authentication stops further reads. No phase evidence or approval is renewed
merely because cached metadata was returned.

Parent, activity, audience, instructor, provider-account and file-content reads
remain live. Fresh pre-submit owner validation and exact captured-file
validation remain mandatory. Avoid creating a new reader for each metadata
call; do create a new phase for an independent validation checkpoint.

`event_runtime.require_timezones(request)` runs before remote preflight and
before Core session startup. It uses the standard system IANA database or the
installed Python `tzdata` package. If unavailable, install `tzdata` in the same
Python environment or configure its system database; do not hardcode a
developer's package path or rerun a full remote preflight first.

Use `event_activation.prepare_request(context, reads, event_number)` to derive
a status-only activation proposal from the verified saved Draft. It preserves
media/material plans and receipts, audience and notification intentions, and
delivery settings. It recomputes activation scope rather than copying a
creation-only reference flag. It neither changes the original request nor
loads or activates anything. An already Active Event is not an activation
retry target.

Preflight evidence contains `read_diagnostics`; preflight and pre-submit save
their phase duration, network GET count, cache hits, authentication refreshes
and zero read-subprocess count under the selected project's Events
`diagnostics/` folder. These counts cover this reader, not independent identity,
CAP-owner or Data Loader processes. Diagnostics contain no URLs, parameters,
tokens, response bodies or attachment bytes.

Optional Publisher, Instruction Language and Training Supplier discovery may
return a complete empty choice list. Leave the optional field unspecified or
resolve its access/configuration before supplying a value. Failed/incomplete
reads still block. Publisher and Training Supplier are single selections;
only Instruction Language accepts multiple selections.
