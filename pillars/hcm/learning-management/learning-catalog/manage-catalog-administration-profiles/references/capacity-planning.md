# CAP capacity planning for up to 50 requested items

Use `scripts/cap_capacity_plan.py` only to partition a reviewed request into
ordered groups. It performs no Fusion read or write, and does not change the
existing 20-root or 20-person **per-load** limits. A 50-item request becomes
20 + 20 + 10. More than 50 requires a separate reviewed request; never truncate.

For contributors selected across multiple CAPs, prefer the
[combined contributor session](contributor-data-loader.md#multiple-caps-one-contributor-session)
within the same twenty-new-row limit. The CSV partitioner below remains a
single-CAP utility; it must not cause a compatible multi-CAP request to be
split into one load per profile. Larger multi-CAP scopes need an explicit
reviewed partition preserving every person-to-CAP association.

For roots, provide JSON on stdin with `rows`, each containing a stable unique
`row_id` matching the reviewed root input. For example:

```sh
python3 scripts/cap_capacity_plan.py roots < reviewed-rows.json
```

The result contains ordered row IDs and zero-based `start`/`end_exclusive`
positions for selecting the original rows. It is an offline partition only;
it does not validate names, target compatibility, privileges, templates or
loader readiness. Keep the full request under the selected project workflow
and use the current session route with `cap_create_session.evaluate` for each selected group. Do not
change the order or substitute rows after review.

For contributors, first select **one** existing active, non-default CAP and
one target. Put the ordinary read request JSON without `people`, and a one-column
`personNumber` CSV, under owner-only private storage outside the repository and
project. The request must use `mode: exact` and the selected CAP `number` with
the existing read-request target fields. Then run:

```sh
python3 scripts/cap_capacity_plan.py contributors \
  --request-file /private/path/cap-request.json \
  --csv-file /private/path/people.csv \
  --private-output /private/path/new-cap-plan
```

The new 0700 directory contains separate 0600 request JSON files, each with
at most 20 person-number selectors in CSV order. Only the count/hash summary
may enter project records. Keep private paths, files and identifiers out of
project artifacts and diagnostics. Duplicates are counted and deduplicated;
invalid CSV rows or more than 50 unique identifiers block the whole plan.
Email CSV remains syntax-only intake because this route has no qualified email
resolver. For each private request, follow the current session route with `cap_contributor_session.evaluate`
and the existing person-selection, security and shared Data Loader gates.

Prepare **only the next group** after the preceding group's outcome has been
independently reconciled. For roots, confirm loader outcome and each CAP root
by the documented readback; a successful initiation alone is insufficient.
For people, confirm criteria and available member evidence, report processing
and effective-access limits, and review no-ops or partial outcomes. A pending,
partial, uncertain, ambiguous or failed outcome stops progression for review.
No automatic retry, subset replay, deletion or continuation is authorized.

Every group gets its own current preflight, immutable preview, exact-load
approval, submission and verification through the existing route. Approval of
the request or a prior group never approves another group. The planner's
`write_eligible: false` is deliberate; it never invokes upload or REST mutation.

Current execution and approval: [current session route](../../references/session-import.md). No saved file-based handoff authorizes execution.
