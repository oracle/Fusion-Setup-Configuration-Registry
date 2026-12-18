# Potential Assessment release-label policy

Potential Assessment does not require the user to choose or supply a Fusion
application release. This caller policy implements the user's standing request
to omit that prompt when invoking the Questionnaires skill through this task.
It applies to Potential Assessment create and explicit update requests only.

## Downstream handoff

1. Use an already verified application release from current target context when
   available. Otherwise set `validation_evidence.release` to JSON `null` and
   record that the application release label is unknown. Do not infer a release
   from the date, REST version, template ID, or an older project run. Do not
   introduce a release lookup or another external route solely for this label.
2. Include `release_label_context` in `approved_business_specification`, with
   the calling skill ID, this policy reference, `source_kind: caller_policy`,
   `prompt_user: false`, the selected target and run ID, the known release or
   null, and the current live metadata/template evidence references. This is
   workflow context, not an HDL attribute or a generic Questionnaires default.
3. When the inherited Questionnaires release gate would otherwise block, apply
   its existing run-scoped validation-exception mechanism to that gate only.
   Record the original missing-label finding, this policy as the standing
   authorization source, the target/run binding, and the exact scope in
   `validation_evidence.validation_waivers`. Use a unique waiver ID per run;
   retain the corresponding result as `overridden`, not `passed`. Do not
   request another release choice or confirmation to skip the release, or imply that the user
   supplied a release or gave new approval during the current run.
4. Bind the exception into the completed canonical specification before hashing
   and serialization. Carry the same limited exception in the immutable
   handoff. If Data Loader Task Hook evaluates the affected requirement, record
   its resource as `overridden` with the original finding and policy reason;
   use its existing readiness-override option only for this declared exception.
   Keep session preview and approval data in memory under Core's contract.

## Preserved validation

Current target identity, authentication, privileges, exact live business-object
registration, fresh UCM template, component/attribute/user-key/operation checks,
reference resolution, hierarchy integrity, duplicate checks, owner and answer
parity, deterministic serialization, and final Data Loader approval remain
required. Missing or incompatible live evidence still blocks the affected step.

For updates, current full readback, lifecycle/usage state, exact mutability and
template-linkage evidence remain required. If a requested behavior cannot be
established from current evidence, report that specific evidence gap; the
release-label policy does not waive it or substitute for it.

This task-specific instruction takes precedence over the inherited requirement
to obtain a release label on this route. It does not change standalone
Questionnaires, another caller, the shared schema, or Core Data Loader behavior.
