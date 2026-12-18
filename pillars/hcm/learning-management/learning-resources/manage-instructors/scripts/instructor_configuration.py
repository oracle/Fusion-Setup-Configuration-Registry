"""Read-only root creation Set and DFF checks; no create-ready attestation."""
from datetime import datetime, timezone
from instructor_validation import BUSINESS_OBJECT, InstructorError, fail, fingerprint
from instructor_endpoints import (REST_CLIENT, PATHS, SET_PROFILE, SET_EFFECTIVE_QUERY,
                                 PROFILE_ROUTES, EFFECTIVE_ROUTES, resource_sets)

def assess_flexfield_metadata(body):
    """Evaluate exposed DFF attributes, independently of Set functionality.

    A describe response is not evidence of child-omission/default semantics.
    Never turn this result into a Task Hook or create-ready attestation.
    """
    result = {"status": "blocked", "requiredCustomFields": [],
              "optionalCustomFields": [], "unknownFields": [],
              "createReady": False, "omissionVerified": False}
    try:
        attributes = body["Resources"][BUSINESS_OBJECT]["children"]["resourcesDFF"]["attributes"]
    except (KeyError, TypeError):
        return {**result, "reason": "dff_metadata_missing"}
    if not isinstance(attributes, list) or not attributes:
        return {**result, "reason": "dff_metadata_missing"}
    names = set()
    for attribute in attributes:
        if not isinstance(attribute, dict):
            return {**result, "reason": "dff_metadata_malformed"}
        name = attribute.get("name")
        if not isinstance(name, str) or not name or name in names:
            return {**result, "reason": "dff_metadata_malformed"}
        names.add(name)
        # These are technical identity/type/display fields, not custom inputs.
        if name in {"ResourceId", "ResourceType", "__FLEX_Context_DisplayValue"}:
            continue
        mandatory = attribute.get("mandatory")
        # Do not coerce strings, missing flags or conflicting declarations.
        if type(mandatory) is not bool or (
            "required" in attribute and attribute["required"] is not mandatory
        ) or ("nullable" in attribute and attribute["nullable"] is not (not mandatory)):
            result["unknownFields"].append(name)
        elif mandatory:
            result["requiredCustomFields"].append(name)
        else:
            result["optionalCustomFields"].append(name)
    if result["unknownFields"]:
        return {**result, "reason": "dff_requiredness_unknown"}
    if result["requiredCustomFields"]:
        return {**result, "reason": "required_dff_input_or_mapping_needed"}
    return {**result, "status": "exposed_fields_optional",
            "reason": "dff_context_defaults_and_child_omission_unverified"}


def inspect_prerequisites(reader, expected_environment):
    """Independent metadata-only readiness; never a create-validation verdict.

    User-selected inspection route authorizes this one fixed describe GET. No
    graph override, person records, arbitrary paths, response-link following,
    registration changes, or deployment jobs are available here.
    """
    if not expected_environment or not reader.expected_origin:
        fail("target_mismatch", "Metadata inspection requires the selected environment and origin.")
    props = reader._target()
    if props.get("environment") != expected_environment:
        fail("target_mismatch", "Configured environment name differs from the inspection target.")
    if not REST_CLIENT.is_file():
        fail("catalog_mismatch", "The declared shared REST client is unavailable.")
    body = reader.get("instructor_metadata", {})
    declarations = []

    def visit(value, path=(), in_dff=False):
        if isinstance(value, dict):
            is_dff = in_dff or value.get("name") == "resourcesDFF"
            if is_dff:
                flags = {k: value[k] for k in ("required", "mandatory", "nullable", "updatable", "insertable")
                         if type(value.get(k)) is bool or (k == "required" and isinstance(value.get(k), list))}
                if flags:
                    declarations.append({"metadataPath": "/".join(path),
                                         "name": value.get("name"), **flags})
            for key, child in value.items():
                visit(child, (*path, key), is_dff or key == "resourcesDFF")
        elif isinstance(value, list):
            for index, child in enumerate(value):
                visit(child, (*path, str(index)), in_dff)

    visit(body)
    return {"status": "metadata_inspected", "environment": expected_environment,
            "origin": reader.expected_origin, "method": "GET", "resource": PATHS["instructor_metadata"],
            "responseFingerprint": fingerprint(body), "topLevelKeys": sorted(body),
            "dffDeclarations": declarations, "dffRequiredness": "unverified",
            "flexfieldAssessment": assess_flexfield_metadata(body),
            "createReady": False,
            "limitation": "Observed describe flags only. Missing fields, child/context metadata or defaults do not establish optionality or safe omission. This result is not Data Loader validation."}


def inspect_set_filter(reader):
    """Use the shared two-profile decision without authorizing a create."""
    def get(path, query=None, allow404=False):
        if path.endswith('/profileValues'):
            code = query['finder'].split('ProfileOptionName=', 1)[1]
            route = next(key for key, value in EFFECTIVE_ROUTES.items() if value == code)
            query = dict(SET_EFFECTIVE_QUERY) if route == 'set_effective' else resource_sets.effective_query(code)
        else:
            route = next(key for key in PROFILE_ROUTES if PATHS[key] == path)
            code = PROFILE_ROUTES[route]
        body = reader.get(route, query or {})
        if isinstance(body, dict) and body.get('evidenceType') == 'profile_option_lookup':
            if not (allow404 and body.get('httpStatus') == 404 and body.get('method') == 'GET'
                    and body.get('path') == path and body.get('profileOptionCode') == code
                    and body.get('target') == reader.expected_origin and body.get('scope') == 'SITE'
                    and body.get('observedAt')):
                fail('configuration', 'Set profile lookup evidence is not the exact definition HTTP 404.')
            return {'httpStatus': 404, 'body': None}
        return {'httpStatus': 200, 'body': body}
    decision = resource_sets.assess(get)
    if decision['outcome'] != 'satisfied':
        fail('configuration', decision['message'])
    evidence = resource_sets.evidence(decision, target=reader.expected_origin,
        scope='CURRENT_USER_SESSION', principal=None, observed_at=datetime.now(timezone.utc).isoformat())
    return {'setFiltering': 'enabled' if decision['enabled'] else 'disabled',
            'setFilteringBasis': decision['basis'], 'omitResourceSet': decision['omitResourceSet'],
            'setFilteringEvidence': evidence, 'setFilteringNotice': decision['message']}


def validate_configuration(reader, expected_environment, scope):
    """Narrow root-only configuration preflight; no approval or write authority."""
    if scope != {"setFiltering": "inspect"}:
        fail("input_validation", "Use setFiltering=inspect. Legacy Set deferral and caller-supplied disabled flags are not accepted.")
    if not expected_environment or not reader.expected_origin or reader._target().get("environment") != expected_environment:
        fail("target_mismatch", "Configuration check requires the selected environment and origin.")
    if not REST_CLIENT.is_file():
        fail("catalog_mismatch", "Shared REST client is unavailable.")
    set_result = inspect_set_filter(reader)
    if set_result["setFiltering"] == "enabled":
        def get_sets(path, query=None):
            route = 'sets_metadata' if path.endswith('/describe') else 'sets'
            return {'httpStatus': 200, 'body': reader.get(route, query or {})}
        choices = resource_sets.list_sets(get_sets)
        resource_sets.require_accessible_sets(choices, target=reader.expected_origin)
        if 'setId' not in reader.loader_attributes():
            fail('configuration', 'Required Set has no registered root loader mapping.')
        set_result.update(accessibleSets=choices, setLoaderAttribute='setId')
    body = reader.get("instructor_metadata", {})
    assessment = assess_flexfield_metadata(body)
    if assessment["status"] != "exposed_fields_optional":
        fail("configuration", assessment["reason"])
    dff = body["Resources"][BUSINESS_OBJECT]["children"]["resourcesDFF"]
    properties = dff.get("properties", {})
    if properties.get("FND_ACFF_ApplicationID") != "10503" or properties.get("FND_ACFF_Type") != "DFF":
        fail("configuration", "Unexpected resource flexfield contract.")
    custom = []
    context = None
    identity = None
    for attr in dff["attributes"]:
        name = attr["name"]
        if name == "ResourceId":
            identity = attr
        elif name == "__FLEX_Context":
            context = attr
        elif name not in {"ResourceType", "__FLEX_Context_DisplayValue"}:
            custom.append(attr)
    if identity is None or identity.get("hasDefaultValueExpression") is not True or context is None:
        fail("configuration", "Missing parent identity default or optional context declaration.")
    if str(len(custom)) != properties.get("FlexMetaShownGlobalNum"):
        fail("configuration", "Global segment count is incomplete or inconsistent.")
    for attr in [*custom, context]:
        if attr.get("hasDefaultValueExpression", False) is not False or any(
            key in attr for key in ("defaultValue", "default", "defaultValueExpression")
        ):
            fail("configuration", "Custom/context default requires an additional supported mapping.")
        if attr is not context and attr.get("properties", {}).get("FND_ACFF_IsGlobal") != "true":
            fail("configuration", "Non-global segment requires context-specific validation.")
    return {"status": "configuration_validated", "environment": expected_environment,
            "origin": reader.expected_origin, "operation": "root_only_create",
            **set_result,
            "dffInputRequired": False, "customFields": [a["name"] for a in custom],
            "responseFingerprint": fingerprint(body), "scopeFingerprint": fingerprint(scope),
            "createReady": False, "runtimeOmissionVerified": False,
            "limitation": "Source and live metadata support omitting optional DFF inputs. Loader validation, task checks, privileges, exact approval and post-load verification remain required."}
