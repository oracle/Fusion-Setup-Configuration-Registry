"""Read-only adapters to existing foundation owners, scoped to Learning Catalog.

No private Learning Resources modules, arbitrary URL input or mutation methods.
Unimplemented provider contracts remain unverified; observations are not grants.
"""
from copy import deepcopy
from urllib.parse import quote, urlsplit
import json

from catalog_access import contract, validate_envelope, binding, assess_access
from catalog_identity import collect as collect_identity, proxy_policy
from catalog_preflight import requirements, applies, loader_observation
import self_paced_text_fields as text_fields
import catalog_cap_intake
import course_cap_replacement as course_cap
import self_paced_content_contract as content_contract
import self_paced_state as spl_state
import self_paced_references as spl_references
import self_paced_cap_replacement as spl_cap
import event_activity_contract as event_contract
import event_capture
import event_schedule_contract as event_schedule
import event_activation
import course_child_eligibility as course_children
import course_association_contract as course_association
import course_combined_create as course_combined
import course_parent_create as course_parent
import course_field_update as course_fields
import course_activation_contract as course_activation
import learning_path_activity_resolver as path_activities
import learning_path_duplicate_check as path_duplicates
from community_create_resolver import SharedReads, VERSION, ResolutionError
from event_read_client import EventReadMixin


class FoundationReads(EventReadMixin, SharedReads):
    def validate_event_provider(self, account, *, request, envelope):
        from event_provider_validation import validate
        return validate(account, request=request, envelope=envelope, reads=self)

    def __init__(self, project, task, **auth_options):
        super().__init__(project, **auth_options)
        self.business_object = contract(task)["resource"]
        self.read_roots = (f"/hcmRestApi/resources/{VERSION}/{self.business_object}",)
        if task == "manage-events":
            self.rest_client = "pillars/hcm/learning-management/learning-catalog/manage-events/scripts/event_rest_client.py"
            from event_resources import ROOTS
            self.read_roots += ROOTS
            self.read_roots += (f'/fscmRestApi/resources/{VERSION}/naturalLanguagesLOV',)
            from event_audience import PATH, DIRECTORIES
            self.read_roots += (PATH, *(v[0] for v in DIRECTORIES.values()))
            self.read_roots += (event_schedule.ROOT, f'/fscmRestApi/resources/{VERSION}/standardLookups',
                                f'/hcmRestApi/resources/{VERSION}/dataLoaderBusinessObjects',
                                f'/hcmRestApi/resources/{VERSION}/learningLookupsLOV')
        if task == "manage-courses":
            # Declared Course dependencies: exact SPL/Event identities, never writes.
            self.read_roots += (course_children.SPL, course_children.EVENTS,)
            # Course audience resolution and independent readback; writes stay in Core.
            from self_paced_audience import PATH as AUDIENCES, GROUPS, PEOPLE
            self.read_roots += (AUDIENCES, GROUPS, PEOPLE)
        if task == "manage-self-paced-learning":
            # Read-only intake choices: category-filtered formats and natural
            # content languages, independent of installed interface languages.
            from self_paced_business_references import PEOPLE
            from self_paced_audience import PATH as AUDIENCES, GROUPS
            self.read_roots += (spl_references.FORMATS, spl_references.LANGUAGES, PEOPLE,
                                AUDIENCES, GROUPS,
                                f'/hcmRestApi/resources/{VERSION}/questionnairesLOV',
                                f'/hcmRestApi/resources/{VERSION}/dataLoaderBusinessObjects')
        if task == "manage-learning-paths":
            from self_paced_audience import PATH as AUDIENCES, GROUPS
            from self_paced_audience import PEOPLE
            self.read_roots += (path_activities.COURSES, AUDIENCES, GROUPS, PEOPLE,
                                f'/fscmRestApi/resources/{VERSION}/naturalLanguagesLOV')
            from learning_path_creation import LOOKUP_UI_ROUTE
            self.read_roots += (LOOKUP_UI_ROUTE,)

    def _audience_loader(self):
        from community_create_resolver import module
        loader = module('event_audience_loader_metadata', 'core/data-loader/scripts/data_loader_metadata.py')
        schema = loader.load_business_object_schema('learningItemAudiences', {'host': self.host, 'auth': None},
            allow_aliases=False, getter=lambda url, auth, stage: self.get(url),
            byte_getter=lambda url, auth, stage: self.get(url, binary=True))
        registration = self.get('/hcmRestApi/resources/latest/dataLoaderBusinessObjects/'+str(schema.business_object_id))
        return schema, registration


def dff_context_children(describe, business_object, contexts):
    """Resolve only named DFF contexts from canonical Describe child metadata.

    The model identifier encodes underscores as _5F. A child name alone is not
    evidence of its context; absent or ambiguous metadata remains unresolved.
    """
    children = describe.get("Resources", {}).get(business_object, {}).get("children", {})
    resolved = {}
    for context in contexts:
        matches = []
        for name, child in children.items():
            props = child.get("properties", {})
            model = props.get("FND_ACFF_ModelID", "")
            if (props.get("FND_ACFF_Type") == "DFF"
                    and props.get("FND_ACFF_ApplicationShortName") == "WLF"
                    and isinstance(model, str)
                    and "_" + context + "_" in model.replace("_5F", "_")):
                matches.append(name)
        if len(matches) == 1:
            resolved[context] = matches[0]
    return resolved


def read_profile_observation(reads, code):
    """Keep a defined profile with no session-effective row distinguishable.

    A zero-row profileValues result does not prove that the profile is absent or
    disabled.  Confirm the definition and configured Site value, then retain an
    explicit unverified effective-value state for the assessor.
    """
    if code == 'ORA_WLF_ROLLUP_ON_COMPLETION':
        # An absent Site item is a normal unset configuration, not a missing
        # profile. Read the complete collection to distinguish it from a failed
        # item GET without swallowing 404, authorization or transport errors.
        base = f'/fscmRestApi/resources/{VERSION}/profileOptions/{code}'
        definition = reads.get(base)
        if definition.get('ProfileOptionName') != code:
            raise ResolutionError('Completion profile definition identity is unverified.')
        effective = reads.pages(f'/fscmRestApi/resources/{VERSION}/profileValues',
                                {'q': "ProfileOptionName='" + code + "'"})
        site = reads.pages(base + '/child/siteProfileOptionValues')
        if (len(effective) > 1 or len(site) > 1
                or any('ProfileOptionValue' not in row for row in site + effective)
                or any(row.get('ProfileOptionName') != code for row in effective)):
            raise ResolutionError('Completion profile values are ambiguous or mismatched.')
        values = [rows[0].get('ProfileOptionValue') if rows else None for rows in (site, effective)]
        if any(value not in (None, 'Y', 'N') for value in values):
            raise ResolutionError('Completion profile returned an unsupported value.')
        return {'code': code, 'site': values[0], 'effective': values[1],
                'evidenceState': 'observed_completion_policy', 'definitionConfirmed': True,
                'siteReadComplete': True, 'effectiveReadComplete': True,
                'siteConfigured': bool(site), 'effectiveReturned': bool(effective)}
    rows = reads.pages(
        f"/fscmRestApi/resources/{VERSION}/profileValues",
        {"q": "ProfileOptionName='" + code + "'"},
    )
    exact = [row for row in rows if row.get("ProfileOptionName") == code]
    if len(exact) > 1:
        return {
            "code": code,
            "site": None,
            "effective": None,
            "evidenceState": "ambiguous_effective_values",
        }
    if not exact:
        definition = reads.get(
            f"/fscmRestApi/resources/{VERSION}/profileOptions/{quote(code, safe='')}"
        )
        site = reads.get(
            f"/fscmRestApi/resources/{VERSION}/profileOptions/{quote(code, safe='')}/child/siteProfileOptionValues/SITE"
        )
        return {
            "code": code,
            "site": site.get("ProfileOptionValue"),
            "effective": None,
            "evidenceState": "defined_no_effective_value",
            "definitionConfirmed": bool(definition),
        }
    site = reads.get(
        f"/fscmRestApi/resources/{VERSION}/profileOptions/{quote(code, safe='')}/child/siteProfileOptionValues/SITE"
    )
    return {
        "code": code,
        "site": site.get("ProfileOptionValue"),
        "effective": exact[0].get("ProfileOptionValue"),
        "evidenceState": "complete",
    }


def attach_course_findings(request, snapshot, facts):
    """Add newly reviewed findings without renewing a retained read snapshot."""
    if request.get('task') != 'manage-courses' or not isinstance(snapshot, dict):
        return
    target = snapshot
    if snapshot.get('source') == course_children.SOURCE:
        target = snapshot.get('membership')
        names = ('field_impact',)
    elif snapshot.get('source') in (course_fields.SOURCE, course_parent.SOURCE):
        names = ('field_references', 'field_semantics', 'field_impact', 'cap_replacement_access')
    else:
        return
    if isinstance(target, dict):
        for name in names:
            if name in facts:
                target.setdefault('owner_findings', {})[name] = deepcopy(facts[name])


def collect(request, project, evidence=None, *, no_proxy=False, reader_factory=FoundationReads,
            identity_reader=collect_identity, properties=None, token_cache=None, deployment_observation=None, apex_evidence=None):
    """Try supported reads before requesting owner evidence; preserve valid facts.

    The legacy deployment_observation argument is accepted but ignored.
    Existing evidence is never renewed just because a different read succeeded.
    Specialized questionnaire/person/resource readers remain task-owned routes.
    """
    if request.get('task') == 'manage-events':
        from event_runtime import require_timezones
        require_timezones(request)
    if request.get('task') == 'manage-learning-paths' and 'path_workbook_row' in request:
        from learning_path_audience import normalize_path_row
        request = normalize_path_row(request, request['path_workbook_row'])
    with proxy_policy(no_proxy):
        url_phase_mode = None
        if request.get('task') == 'manage-self-paced-learning' and 'url_publication' in request:
            import self_paced_url_lifecycle as url_lifecycle
            url_lifecycle.original(request)  # Validate before any technical enrichment.
            url_phase_mode = request['url_publication']['mode']
        auth_options = {}
        if properties is not None:
            auth_options["properties"] = properties
        if token_cache is not None:
            auth_options["token_cache"] = token_cache
        reads = reader_factory(project, request["task"], **auth_options)
        if any(request[k] != getattr(reads, k) for k in ("environment", "host", "runbook_ref")):
            raise ResolutionError("Request differs from the selected Run Book target")
        selected_cap = None
        if spl_cap.applies(request):
            request, _ = spl_cap.resolve(request, reads)
        elif course_cap.applies(request):
            request, _ = course_cap.resolve(request, reads)
        elif (request.get('cap_intent') or 'cap_name' in request
              or request.get('task') == 'manage-courses' and request.get('operation') == 'create'
              and request.get('cap_number') != request.get('inputs', {}).get(catalog_cap_intake.FIELD)):
            request, selected_cap = catalog_cap_intake.resolve(request, reads)
        request, current = identity_reader(request, no_proxy=no_proxy, **auth_options)
        if request['task'] == 'manage-events' and hasattr(reads, 'begin_event_phase'):
            reads.begin_event_phase('preflight', request['principal'], request=request, evidence=current)
        if request.get('task') == 'manage-learning-paths' and request.get('operation') == 'create':
            from learning_path_publisher import resolve as resolve_publisher
            request = resolve_publisher(request, reads)
            current['binding'] = binding(request)
        if request.get('intake_reference_version') == 1:
            if assess_access(request, current)['status'] != 'satisfied':
                raise ResolutionError('Fusion access for reading learning choices could not be verified.', 'auth/authz')
            if evidence is not None:
                # A continued preparation retains the exact still-fresh choice
                # observation bound to its other evidence. Do not change its
                # fingerprint by silently replacing timestamps on each pass.
                if not validate_envelope(request, evidence):
                    raise ResolutionError('SPL-EVIDENCE-EXPIRED: retained preparation needs a fresh evidence collection; your business answers are retained')
                spl_references.validate_resolution(request)
            else:
                options = spl_references.collect_options(request, reads, kinds=spl_references.needed(request))
                request = spl_references.enrich(request, options)
            # Deterministic enrichment changes the request fingerprint, not the
            # observed identity or its original timestamp/expiry.
            current['binding'] = binding(request)
        if url_phase_mode is not None:
            # CAP/reference owners may legitimately enrich a new preparation.
            # Rebind the phase before collecting facts, not an accepted receipt.
            enriched = deepcopy(request)
            enriched.pop('url_publication')
            enriched['inputs']['learningItemStatus'] = 'ORA_ACTIVE'
            request = url_lifecycle.draft_request(enriched,
                controlled_acceptance=url_phase_mode == 'controlled_acceptance')
            current['binding'] = binding(request)
        if evidence is not None and not validate_envelope(request, evidence):
            raise ResolutionError("SPL-EVIDENCE-EXPIRED: supplied evidence is invalid, expired or bound to another request; it cannot be replaced by an assessed result")
        if validate_envelope(request, evidence):
            combined = deepcopy(evidence)
            combined.update(identity=current["identity"], scim=current["scim"])
        else:
            combined = current
        facts = combined.setdefault("foundations", {})
        if request.get('intake_reference_version') == 1:
            facts.update(spl_references.findings(request))
        observations = combined.setdefault("read_observations", {})
        failures = combined.setdefault("read_failures", [])
        # Same-run caching includes failed reads, so an optional field check
        # does not retry a failed prerequisite or duplicate successful reads.
        read_cache = {}
        def once(key, reader):
            if key not in read_cache:
                try:
                    read_cache[key] = (True, reader())
                except Exception as exc:
                    read_cache[key] = (False, exc)
            ok, value = read_cache[key]
            if not ok:
                raise value
            return value

        def describe():
            return once("describe", lambda: reads.get(f"/hcmRestApi/resources/{VERSION}/{reads.business_object}/describe"))

        snapshot = facts.get('self_paced_snapshot', {})
        current_snapshot = (validate_envelope(request, snapshot) and snapshot.get('source') == spl_state.SOURCE
                            and snapshot.get('complete') is True)
        if (request.get('task') == 'manage-self-paced-learning' and request.get('operation') != 'read'
                and (spl_state.create_linkage.generated(request)
                     or not current_snapshot)
                and any(rule['kind'] == 'self_paced_snapshot' and applies(rule, request)
                        for rule in requirements(request['task'])['requirements'])):
            import self_paced_registration_audit as registration_audit
            producer = (registration_audit.observe_deployed if spl_state.create_linkage.generated(request)
                        else registration_audit.observe_ordinary)
            try:
                schema, registration = once('loader', reads.loader)
                audit = registration_audit.inventory(schema, registration, describe())
                retained = facts.get('registration_qualification')
                if isinstance(retained, dict) and retained.get('source') == 'reviewed_owner_evaluation':
                    # Keep the owner's original provenance/times if its current
                    # metadata and operation checks still pass.
                    registration_audit.qualify(request, audit, retained)
                else:
                    if request.get('operation') in ('update', 'activate', 'deactivate'):
                        import self_paced_date_transport as date_transport
                        facts['date_transport'] = date_transport.collect(request, combined, audit, registration,
                            reads, facts.get('date_mapping_owner_evidence'))
                    facts['registration_qualification'] = producer(request, combined, schema, registration, describe())
                facts.pop('registration_qualification_diagnostic', None)
            except Exception as error:
                from self_paced_diagnostics import diagnostic
                problem = {'requirement': 'registration_qualification', 'status': 'unverified',
                           **diagnostic(error, 'registration_qualification')}
                if isinstance(error, (ValueError, KeyError, TypeError, AttributeError)):
                    # A mapping/input discrepancy is not a failed permission
                    # read. Keep its root cause separate from loader access.
                    facts['registration_qualification_diagnostic'] = problem
                else:
                    failures.append(problem)
                if request.get('operation') in ('update', 'activate', 'deactivate'):
                    # Retain the failed owner evidence for diagnosis, but never
                    # reuse a prior snapshot after its registration check fails.
                    facts.pop('self_paced_snapshot', None)
                    facts['registration_qualification_diagnostic'] = problem

        for rule in requirements(request["task"])["requirements"]:
            if not applies(rule, request):
                continue
            existing = facts.get(rule["id"])
            event_create = rule["id"] == "child_eligibility" and event_contract.applies(request)
            course_source = {"learning_path_evaluation": 'learning_path_evaluation.collect',
                             "self_paced_snapshot": spl_state.SOURCE,
                             "self_paced_audience": 'self_paced_audience.collect',
                             "learning_path_audience": 'learning_path_audience.collect',
                             "learning_path_duplicate_title": path_duplicates.SOURCE,
                             "course_parent_identity": course_parent.SOURCE,
                             "course_field_update": course_fields.SOURCE,
                             "course_spl_selection": course_children.SOURCE,
                             "course_association": course_association.SOURCE,
                             "course_activation": course_activation.SOURCE}.get(rule["kind"])
            if rule['kind'] == 'dff' and request['task'] == 'manage-learning-paths' and request.get('dff_values'):
                course_source = 'learning_path_dff_load.collect'
            if rule['kind'] == 'course_copy':
                course_source = 'course_copy_workflow.collect_observation'
            if rule["kind"] == "course_association" and course_combined.applies(request):
                course_source = course_combined.SOURCE
            if (validate_envelope(request, existing)
                    and (not course_source or existing.get("source") == course_source)
                    and (rule['kind'] != 'self_paced_audience' or existing.get('loader'))
                    and (not event_create or existing.get("source") == event_contract.SOURCE)):
                attach_course_findings(request, existing, facts)
                if rule['kind'] == 'self_paced_snapshot':
                    for name in ('field_references', 'language', 'business_references', 'field_semantics', 'field_impact', 'processing', 'parent_type', 'content_readiness', 'cap_replacement_access'):
                        if name in facts:
                            existing.setdefault('owner_findings', {})[name] = deepcopy(facts[name])
                continue
            fact = {k: current[k] for k in ("binding", "checked_at", "expires_at")}
            fact.update(provider=rule["provider"], source=rule["route"])
            try:
                if rule['kind'] == 'learning_path_evaluation':
                    from learning_path_evaluation import collect as collect_evaluation
                    schema, _ = once('loader', reads.loader)
                    facts[rule['id']] = collect_evaluation(request, combined, schema, describe(), reads)
                elif rule['kind'] == 'course_audience':
                    from course_audience import collect as collect_course_audience
                    facts[rule['id']] = collect_course_audience(request, combined, reads)
                elif rule['kind'] == 'learning_path_audience':
                    from learning_path_audience import collect as collect_path_audience
                    facts[rule['id']] = collect_path_audience(request, combined, reads)
                elif rule['kind'] == 'event_update':
                    import event_update
                    schema, _ = once('loader', reads.loader)
                    facts[rule['id']] = event_update.collect(request, current, reads, schema, describe())
                elif rule['kind'] == 'event_audience':
                    from event_audience import collect as collect_event_audience
                    facts[rule['id']] = collect_event_audience(request, combined, reads)
                elif rule['kind'] == 'self_paced_audience':
                    from self_paced_audience import collect as collect_audience
                    facts[rule['id']] = collect_audience(request, combined, reads)
                elif rule["kind"] == "learning_path_duplicate_title":
                    facts[rule["id"]] = path_duplicates.collect_observation(request, combined, reads, describe())
                elif rule["id"] == "child_eligibility" and path_activities.applies(request):
                    facts[rule["id"]] = path_activities.collect_observation(request, combined, reads)
                elif rule["id"] == "child_eligibility" and event_contract.applies(request):
                    schema, registration = once("loader", reads.loader)
                    facts[rule["id"]] = event_contract.collect_observation(
                        current, schema, registration, describe(), apex_evidence)
                    if request.get('inputs', {}).get('event', {}).get('learningItemNumber'):
                        import event_number_contract
                        if not validate_envelope(request, facts.get('event_number_uniqueness')):
                            facts['event_number_uniqueness'] = event_number_contract.collect(request, current, reads)
                elif rule['id'] == 'schedule_resources' and request['task'] == 'manage-events':
                    import event_delivery
                    if event_delivery.applies(request):
                        schema, _ = once('loader', reads.loader)
                        facts['event_delivery'] = event_delivery.collect(request, current, reads, schema, describe())
                        event_delivery.require_execution(request, facts)
                    import event_provider_contract as event_provider
                    if event_provider.applies(request):
                        schema, _ = once('loader', reads.loader)
                        facts['event_provider'] = event_provider.collect(request, current, reads, schema, describe())
                        event_provider.require_execution(request, facts)
                    facts[rule['id']] = event_schedule.collect(request, current, reads,
                        provider_fact=facts.get('event_provider'),
                        snapshot=facts.get('event_update_snapshot' if request['operation'] == 'update'
                                           else 'event_activation_snapshot'))
                elif rule['id'] in ('lifecycle', 'activation') and request['task'] == 'manage-events' and request['operation'] == 'activate':
                    snapshot = once('event_activation', lambda: event_activation.collect(request, current, reads))
                    facts['event_activation_snapshot'] = snapshot
                    facts[rule['id']] = {**fact, 'checks': [
                        {'name': name, 'result': 'pass', 'evidence_ref': event_activation.SOURCE}
                        for name in rule['checks']]}
                elif rule["kind"] == "dff":
                    fact["describe"] = describe()
                    fact["context_children"] = dff_context_children(
                        fact["describe"], reads.business_object, rule["contexts"])
                    if request['task'] == 'manage-learning-paths' and request.get('dff_values'):
                        import learning_path_dff_load as path_dff
                        schema, registration = once('loader', reads.loader)
                        current_dff = path_dff.read_current(request, reads, fact['context_children']) if request['operation'] == 'update' else None
                        fact = path_dff.collect(request, combined, schema, registration, fact['describe'], fact['context_children'], current_dff)
                    if request['task'] == 'manage-courses' and request.get('dff_values'):
                        import course_dff
                        schema, _ = once('loader', reads.loader)
                        fact['course_mapping'] = course_dff.execution_blocker(request['dff_values'], fact['describe'], schema)
                    facts[rule["id"]] = fact
                elif rule["kind"] == "profile":
                    values = [read_profile_observation(reads, code) for code in rule["codes"]]
                    fact["observations"] = values
                    facts[rule["id"]] = fact
                elif rule["id"] == "loader_registration":
                    schema, registration = once("loader", reads.loader)
                    # Exact registration/template reads precede task-specific
                    # operation and artifact validation; never infer write access.
                    observations[rule["id"]] = loader_observation(current, schema, registration)
                    if request['task'] == 'manage-events':
                        facts['event_source_sections'] = event_capture.registration(current, schema)
                elif rule["kind"] == "self_paced_text_fields":
                    schema, _ = once("loader", reads.loader)
                    facts[rule["id"]] = text_fields.observation(current, describe(), schema)
                elif rule["kind"] == "self_paced_content":
                    schema, registration = once("loader", reads.loader)
                    facts[rule["id"]] = content_contract.collect_observation(
                        combined, schema, registration, describe(), reads, request)
                elif rule['kind'] == 'self_paced_snapshot':
                    problem = facts.get('registration_qualification_diagnostic')
                    if request.get('operation') in ('update', 'activate', 'deactivate') and problem:
                        facts[rule['id']] = {**fact, 'complete': False, 'status': 'skipped',
                            'skipped_due_to': 'registration_qualification', 'diagnostic': deepcopy(problem)}
                        continue
                    schema, registration = once('loader', reads.loader)
                    if spl_state.create_linkage.generated(request):
                        import self_paced_generated_identity as generated_identity
                        # Current target metadata is the authority for preparation.
                        # Never substitute another project's acceptance when this
                        # read fails, or depend on developer-machine inventories.
                        mapping = spl_state.collect_mapping(request, combined, schema, registration, describe())
                        facts['generated_identity_registration'] = mapping['registration_contract']
                        facts['generated_identity_qualification'] = generated_identity.qualify(request, combined, reads,
                            mapping['registration_contract'], facts.get('registration_qualification'),
                            request.get('generated_identity_controls'),
                            describe=describe())
                    facts[rule['id']] = spl_state.collect_observation(request, combined, schema, registration, describe(), reads)
                    owned_content = facts[rule['id']].get('owner_findings', {}).get('content_readiness')
                    if owned_content is not None and 'content_readiness' not in facts:
                        facts['content_readiness'] = deepcopy(owned_content)
                elif rule['kind'] == 'course_copy':
                    import course_copy_workflow as course_copy
                    schema, registration = once('loader', reads.loader)
                    facts[rule['id']] = course_copy.collect_observation(request, combined, schema, registration, describe(), reads)
                    facts['direct_rest_exception'] = course_copy.exception_evidence(request, facts[rule['id']])
                elif rule["kind"] == "course_spl_selection":
                    facts[rule["id"]] = course_children.collect_observation(request, combined, reads)
                elif rule["kind"] == "course_field_update":
                    schema, registration = once("loader", reads.loader)
                    facts[rule["id"]] = course_fields.collect_observation(
                        request, combined, schema, registration, describe(), reads)
                elif rule["kind"] == "course_parent_identity":
                    schema, registration = once("loader", reads.loader)
                    facts[rule["id"]] = course_parent.collect_observation(
                        request, combined, schema, registration, describe(), reads)
                elif rule["kind"] == "course_association":
                    schema, registration = once("loader", reads.loader)
                    facts[rule["id"]] = course_association.collect_observation(current, schema, registration, describe())
                    if course_combined.applies(request):
                        facts[rule["id"]] = course_combined.collect_observation(
                            request, current, schema, registration, describe(), facts[rule["id"]])
                elif rule["kind"] == "course_activation":
                    observed = course_activation.collect_observation(request, combined, reads,
                        session=request.get('artifact_sha256') in (None, ''), describe=describe())
                    schema, registration = once("loader", reads.loader)
                    observed["loaderContract"] = course_activation.collect_mapping(current, schema, registration, describe())
                    facts[rule["id"]] = observed
                elif (rule['id'] == 'content_readiness' and request['task'] == 'manage-self-paced-learning'
                      and request['operation'] == 'create' and not content_contract.binary_applies(request)):
                    facts[rule['id']] = content_contract.url_format_observation(request, combined)
                elif rule["id"] == "cap_readiness" and request.get("cap_number"):
                    observations[rule["id"]] = {**fact, "response": selected_cap if selected_cap is not None else reads.cap(request["cap_number"])}
            except Exception as error:
                # Do not leak auth bodies or infer a denied mutation from a failed GET.
                from self_paced_diagnostics import diagnostic
                problem=diagnostic(error,rule['id'])
                if request['task']=='manage-events' and str(error).startswith('EVT-ACTIVITY-DATE-MAPPING:'):
                    problem={'code':'EVT-ACTIVITY-DATE-MAPPING','cause':'EVT-ACTIVITY-DATE-MAPPING',
                             'stage':rule['id'],'failure_class':'catalog_mismatch',
                             'message':'Activities PATCH lacks its own registered effectiveOf transport control; the parent control is insufficient.',
                             'next_action':'Learning Events/Data Loader owner must qualify the component date-effective header mapping. Preserve existing records; do not publish registration or retry this load automatically.',
                             'submission_possible':False,'automaticRetry':False}
                failures.append({"requirement": rule["id"], "status": "unverified",
                                 **problem})
        if request['task'] == 'manage-courses' and request.get('execution_route', 'data_loader') == 'data_loader':
            try:
                import course_capture
                schema, _ = once('loader', reads.loader)
                facts['course_source_sections'] = course_capture.registration(current, schema)
            except Exception:
                facts.pop('course_source_sections', None)
                failures.append({'requirement': 'course_source_sections', 'status': 'unverified',
                                 'next_action': 'Obtain current Course template and component headers'})
        if (request.get('task') == 'manage-self-paced-learning' and request.get('operation') == 'create'
                and facts.get('self_paced_snapshot', {}).get('complete') is True):
            import self_paced_url_lifecycle as url_lifecycle
            for name, finding in url_lifecycle.readiness_findings(request, combined).items():
                # An explicit current owner finding (including a denial) wins.
                if not validate_envelope(request, facts.get(name)):
                    facts[name] = finding
        if request.get('creation_adapter') == 1 and request.get('task') == 'manage-learning-paths' and request.get('operation') == 'create':
            import learning_path_creation as creation
            try:
                schema, registration = once('loader', reads.loader)
                planned = creation.rows(request, facts.get('child_eligibility'))
                choices = creation.collect_choices(request, combined, planned, describe(), reads)
                facts['creation'] = creation.collect(request, combined, schema, registration, describe(),
                    choices=choices)
            except (ValueError, KeyError, TypeError, AttributeError) as error:
                facts['creation'] = {**{k:combined[k] for k in ('binding','checked_at','expires_at')},
                    'provider':creation.PROVIDER,'source':creation.SOURCE,'status':'unverified','reason':str(error)}
        if request['task'] == 'manage-events' and hasattr(reads, 'event_diagnostic'):
            combined['read_diagnostics'] = reads.event_diagnostic()
            reads.save_event_diagnostic()
        return request, combined
