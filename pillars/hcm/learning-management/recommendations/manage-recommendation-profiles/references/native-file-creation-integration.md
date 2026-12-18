# Controlled native-file creation

This route uses the existing Recommendations task, current project/active Run Book,
Core Data Loader session and exact Core approval. It does not add a transport,
consent bypass or direct REST mutation. Use only one omitted-number create with
SPECIFIC profile type, exclusively Learning Item resources and exclusively native
person-number/email-file criteria. Mixed audience/resource scenarios and the
current-role provider gates retain their existing limits.

New proposals derive `nativeCreationContract` version 3 with scope
`native_file_configuration_creation`. It declares staged checks, not observed
success. Bare/old requests without this contract retain their previous native
provider gate. Rebuild a changed proposal and Core capture/preview; never migrate
or reconstruct an approval. The contract is outside Fusion payload fields.

1. Resolve the user's people, items, current codes, dates, administrator/loader
   access and Grow setting through existing owner/Core readers. Capture the file
   once, preserving bytes and scope; use recommendation_native_files.prepare and
   its exact person-ID recheck. Do not invent employee identifiers or use a list
   merely because a file parser accepted it.
2. At REC-LOOKUPS acquire current Core schema/template and file-link metadata.
   Use recommendation_workbook with the exact request. The two linking fields
   require the current text surrogate type/role and capacity for the captured
   nonnumeric keys. Missing public exclusion flags are allowed for new safe
   keys; exposed/supplied contradictions still block. Retain schema and optional
   mapping observations in memory with the current target/principal/task.
3. Start the ordinary Core session. Construct recommendation_native_flow.NativeCreation
   from the immutable proposal and exact scope. Call prepare_preview with
   native_schema and optional native_key_mappings, the current guarded CoreReads,
   two distinct positive profile-number controls, and the owning workflow's real
   evaluate_rule callback for every non-native task check. No canned pass set is
   acceptable. Capture comparison includes exact file bytes and criterion linkage.
   Missing/short/wrong schema, changed bytes, scope drift or failed earlier checks
   stop before preview. The saved-list access subcheck is not applicable here;
   the actual file/person/access checks remain the callback's responsibility.
4. Display Core's returned immutable preview unchanged and wait for its exact
   contextual approval. This adapter sends rules/preview only. Submission stays
   in the owning Core session. Core expiry and the existing disclosed freshness
   boundary remain unchanged. After accepted submission call record_submission
   once with Core's actual receipt; schema and exact capture bind it. A missing
   receipt requires reconciliation, never another create.
5. Monitor the existing request through Core. recover_configuration requires
   complete successful counts/errors, unchanged metadata controls and exact unique
   guarded identity recovery. It reads the exact generated profile including
   profileCriteria.personListAttachment. Complete child metadata must establish
   the native criterion, generated IDs, one linked FILE, matching name/size and no
   attachment errors. Returned bytes must match; omitted bytes stay unverified.
   Partial children, ambiguity, mismatch and failed readback cannot pass.
6. Observe correlated normal processing separately through the declared Core ESS
   status/log path. This adapter submits no additional job. Report configuration,
   process result and diagnostics separately. Exact bytes, complete effective
   audience, originating-profile lineage and delivery remain unverified unless
   independently observed; metadata acceptance never proves them.

Local regression tests use synthetic provider observations and Core rule/preview
contracts. They do not certify a FaaS4 create. The live test still requires all
current checks, the actual Core preview and approval, its receipt and independent
post-load reads. Preserve errors, partial outcomes and original receipts; no
automatic replay, registration mutation, withdrawal or cleanup is introduced.

### Complete returned-link readback

When CoreReads requests native attachments, recommendation_native_files.readback
follows only advertised child links under the exact profile/criterion ancestry.
Same-origin HTTPS links may use the explicit default port 443. It reads complete
root children and native attachment children, bounded to 20 pages/60 seconds;
invalid counts/offsets, nonadvancing/repeated pages, foreign links and partial
results block verification. No missing expanded-child metadata is treated as
proof of an empty collection, and no attachment URL is guessed. Principal checks
bracket the read.
