"""Read-only parent creation resolution for the three Learning Catalog tasks.

No mutation, approval, upload or arbitrary endpoint interface is exposed.
External transport/authentication and registration selection remain core-owned.
"""
from __future__ import annotations

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security


import argparse
from datetime import date, datetime, timezone, timedelta
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import threading
from urllib.parse import urlsplit, parse_qsl

AREA = Path(__file__).resolve().parents[1]
REPO = AREA.parents[3]
VERSION = "11.13.18.05"
ROOT = f"/hcmRestApi/resources/{VERSION}/learningCommunities"
TASKS = {
    "manage-official-communities": ("Manage Official Communities", "CUSTOM_OFFICIAL_COMMUNITIES", "ORA_OFFICIAL_COMMUNITY"),
    "manage-topics": ("Manage Topics", "CUSTOM_TOPICS", "ORA_TOPIC_COMMUNITY"),
    "manage-categories": ("Manage Categories", "CUSTOM_CATEGORIES", "ORA_CATEGORY_COMMUNITY"),
}
ALIASES = {
    "official community": "manage-official-communities", "official communities": "manage-official-communities",
    "topic": "manage-topics", "topics": "manage-topics", "topic community": "manage-topics", "topic communities": "manage-topics",
    "category": "manage-categories", "categories": "manage-categories", "category community": "manage-categories",
    "category communities": "manage-categories",
}
LOOKUPS = {
    "learningItemSubType": "ORA_WLF_COMMUNITY_TYPE_CODE",
    "learningItemStatus": "ORA_WLF_LI_STATUS",
    "learningItemVisibility": "ORA_WLF_SS_CMNTY_VISIBILITY",
}
SOURCE_LABEL = "FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64_260924.0400.S"
# Named source defaults, never a blanket exemption for unknown mandatory fields.
SERVER_GENERATED = frozenset({
    "learningItemId", "learningItemNumber", "EffectiveStartDate", "EffectiveEndDate",
    "effectiveStartDate", "effectiveEndDate", "learningItemCreationDate",
    "learningItemLastModifiedDate", "CreatedBy", "LastUpdatedBy", "CreationDate",
    "LastUpdateDate", "LastUpdateLogin", "ObjectVersionNumber", "CreatedById",
    "LastUpdatedById", "Language", "SourceLang", "CommunityId", "Uuid", "learningItemPublishedDate",
})


def contract_fingerprint():
    paths = [Path(__file__), AREA / "references/community-create-contract.md",
             AREA / "scripts/community_intake_defaults.py",
             AREA / "scripts/community_registration_contract.py",
             AREA / "scripts/community_dff_assessment.py",
             AREA / "scripts/catalog_access.py", AREA / "scripts/catalog_preflight.py",
             AREA / "scripts/catalog_identity.py", AREA / "scripts/catalog_foundations.py",
             AREA / "references/preflight-contract.md"]
    paths.append(AREA / "references/topic-contribution-assessment.md")
    paths.extend(AREA / task / "references/access-contract.json" for task in TASKS)
    paths.extend(AREA / task / "references/foundation-contract.json" for task in TASKS)
    return fingerprint({str(p.relative_to(AREA)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})


def access_request(request, reads, principal):
    slug, inputs, _ = normalize(request)
    return {"task": slug, "operation": "create", "environment": reads.environment,
            "host": reads.host, "runbook_ref": reads.runbook_ref, "principal": principal,
            "inputs": inputs, "scope": {}, "cap_number": inputs.get("cap_number")}


class ResolutionError(ValueError):
    def __init__(self, message, failure_class="input_validation"):
        super().__init__(message)
        self.failure_class = failure_class


def module(name, path):
    if path in ('core/data-loader/scripts/load_session.py',
                'core/data-loader/scripts/upload_and_initiate.py',
                'core/data-loader/scripts/xlsx_sample_workbook.py'):
        common = REPO / 'pillars/hcm/learning-management/learning-management-common/scripts'
        if str(common) not in sys.path:
            sys.path.insert(0, str(common))
        import learning_core
        return learning_core.provider_for(path)
    directory = str((REPO / path).parent)
    if directory not in sys.path:
        sys.path.insert(0, directory)
    spec = importlib.util.spec_from_file_location(name, REPO / path)
    obj = importlib.util.module_from_spec(spec)
    sys.modules[name] = obj
    spec.loader.exec_module(obj)
    return obj


def fingerprint(request):
    return hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()


def loader_fingerprint(schema, registration):
    return fingerprint({"registration": registration,
                        "sections": {name: list(section.attribute_names) for name, section in schema.sections_by_discriminator.items()},
                        "attributes": getattr(schema, "attributes", {}),
                        "components": getattr(schema, "components", [])})


OWNERS = {
    "summary_mapping": "learning-catalog",
    "contributions": "learning-catalog",
    "loader_create": "core.data-loader",
    "required_fields": "learning-catalog",
    "cap_usability": "hcm.learning-management.learning-catalog.manage-catalog-administration-profiles",
    "cap_association": "hcm.learning-management.learning-catalog.manage-catalog-administration-profiles",
    "authorization": "hcm.hcm-security",
    "required_custom_fields": "core.fusion-api.apps-common.descriptive-flexfields",
    "community_surface": "core.fusion-api.apps-common.profile-options",
}


def owner_fact(evidence, name, request, reads):
    """Validate attributed workflow evidence, not its truth or user authorization.

    Evidence must be independently reviewed by its named owner. No supplied
    status bypasses live lookup/schema/template checks or authorizes a write.
    """
    try:
        now = datetime.now(timezone.utc)
        start = datetime.fromisoformat(evidence["checked_at"].replace("Z", "+00:00"))
        end = datetime.fromisoformat(evidence["expires_at"].replace("Z", "+00:00"))
        valid = (start.tzinfo and end.tzinfo and start <= now < end
                 and evidence["host"] == reads.host
                 and evidence["environment"] == reads.environment
                 and evidence["runbook_ref"] == reads.runbook_ref
                 and evidence["request_fingerprint"] == fingerprint(request))
        fact = evidence["checks"][name]
        valid = valid and fact["owner"] == OWNERS[name] and fact["status"] == "verified"
        valid = valid and isinstance(fact["source"], str) and bool(fact["source"].strip())
        if not valid or not isinstance(fact.get("facts"), dict):
            raise ValueError()
        return fact
    except (KeyError, TypeError, AttributeError, ValueError):
        raise ResolutionError(f"Current request/target-bound {name} evidence is required from {OWNERS[name]}.") from None


def select_task(selected=None, object_type=None):
    """Resolve explicit type slots, never search a title or arbitrary prompt."""
    def resolve(value):
        if value is None:
            return None
        value = " ".join(str(value).strip().lower().split())
        if value in TASKS:
            return value
        for slug, (_, code, _) in TASKS.items():
            if value in (code.lower(), "hcm.learning-management.learning-catalog." + slug):
                return slug
        return ALIASES.get(value)
    a, b = resolve(selected), resolve(object_type)
    if selected is not None and a is None or object_type is not None and b is None:
        raise ResolutionError("Choose Official Community, Topic, or Category; the supplied type is ambiguous or unsupported.")
    if a and b and a != b:
        raise ResolutionError("Selected task conflicts with requested object type; clarify the type.")
    if not (a or b):
        raise ResolutionError("Specify Official Community, Topic, or Category; no type is inferred from the title.")
    return a or b


def normalize(request):
    if not isinstance(request, dict) or set(request) - {"task", "object_type", "inputs"}:
        raise ResolutionError("Request accepts task, object_type and inputs only.")
    slug = select_task(request.get("task"), request.get("object_type"))
    inputs = request.get("inputs", {})
    allowed = {"title", "summary", "visibility", "member_contributions", "cap_number", "unified_listing", "custom_fields",
               "cap_intent", "require_redwood_summary_equivalence", "generate_summary"}
    if not isinstance(inputs, dict) or set(inputs) - allowed:
        raise ResolutionError("Unsupported parent input; route child operations separately.")
    title = inputs.get("title")
    if not isinstance(title, str) or not title.strip():
        raise ResolutionError("A user-provided title is required.")
    for field in ("summary", "visibility", "cap_number"):
        if field in inputs and (not isinstance(inputs[field], str) or not inputs[field].strip()):
            raise ResolutionError(f"{field} must be nonempty text when supplied.")
    for field in ("member_contributions", "unified_listing", "require_redwood_summary_equivalence", "generate_summary"):
        if field in inputs and type(inputs[field]) is not bool:
            raise ResolutionError(f"{field} must be a boolean.")
    if slug == "manage-categories" and inputs.get("member_contributions"):
        raise ResolutionError("Categories do not support member contributions; the request was not changed.")
    if not isinstance(inputs.get("custom_fields", {}), dict):
        raise ResolutionError("custom_fields must be an object.")
    if "cap_intent" in inputs and (inputs["cap_intent"] not in ("administration_context", "association") or not inputs.get("cap_number")):
        raise ResolutionError("cap_intent requires cap_number and must be administration_context or association.")
    fields = {"learningItemType": "ORA_COMMUNITY", "learningItemSubType": TASKS[slug][2],
              "learningItemStatus": "ORA_ACTIVE", "learningItemTitle": title,
              "persona": "ORA_SPECIALIST"}
    if inputs.get("visibility", "Open").casefold() in ("open", "ora_public"):
        fields["learningItemVisibility"] = "ORA_PUBLIC"
    return slug, dict(inputs), fields


def resource(describe, name):
    resources = describe.get("Resources", {}) if isinstance(describe, dict) else {}
    if isinstance(resources, dict) and isinstance(resources.get(name), dict):
        return resources[name]
    raise ResolutionError("Describe does not expose the exact requested resource.")


def attributes(desc):
    rows = desc.get("attributes")
    if not isinstance(rows, list) or any(not isinstance(x, dict) or not x.get("name") for x in rows):
        raise ResolutionError("Describe attributes are incomplete.")
    result = {x["name"]: x for x in rows}
    if len(result) != len(rows):
        raise ResolutionError("Describe contains duplicate attribute names.")
    return result


def lookup_path(attr):
    """Accept advertised links or named resource connections, never probe bases."""
    lov = attr.get("lov", {})
    if not isinstance(lov, dict):
        raise ResolutionError("Field LOV metadata is missing.")
    candidates = [lov.get(k) for k in ("href", "resourcePath", "resourceBasePath") if lov.get(k)]
    for link in lov.get("links", []):
        if isinstance(link, dict) and link.get("rel") in ("self", "lov"):
            candidates.append(link.get("href"))
    for path in candidates:
        parsed = urlsplit(str(path))
        if re.fullmatch(r"/(?:fscm|hcm)RestApi/resources/[^/]+/commonLookupsLOV", parsed.path):
            return str(path).split("?", 1)[0]
    connection = lov.get("resourceBasePathConnection")
    if lov.get("resourceName", lov.get("name")) == "commonLookupsLOV" and connection in ("FscmRestApi", "HcmRestApi"):
        return f"/{'fscm' if connection == 'FscmRestApi' else 'hcm'}RestApi/resources/{VERSION}/commonLookupsLOV"
    # Fusion's compact Describe often publishes only childRef/attributeMap.
    # The reviewed VO supplies the missing ResourceLOV FscmRestApi connection.
    # Use that maintained contract only for these exact fields and validate the
    # service's own Describe before requesting values. Never probe both bases.
    mappings = lov.get("attributeMap", [])
    if (not candidates and connection is None and attr.get("name") in LOOKUPS
            and lov.get("resourceName", lov.get("name")) in (None, "commonLookupsLOV")
            and isinstance(mappings, list)
            and {"source": "LookupCode", "target": attr["name"]} in mappings):
        return f"/fscmRestApi/resources/{VERSION}/commonLookupsLOV"
    raise ResolutionError("Describe lacks an authoritative commonLookupsLOV service connection or link.")


def lookup_metadata(payload):
    desc = resource(payload, "commonLookupsLOV")
    if not {"LookupCode", "Meaning"}.issubset(attributes(desc)):
        raise ResolutionError("Lookup service Describe does not expose code/meaning attributes.")
    finders = desc.get("collection", {}).get("finders", [])
    found = [f for f in finders if isinstance(f, dict) and f.get("name") == "LookupTypeFinder"]
    if len(found) != 1 or not any(a.get("name") == "LookupType" for a in found[0].get("attributes", []) if isinstance(a, dict)):
        raise ResolutionError("Lookup service Describe does not confirm LookupTypeFinder and LookupType parameter.")


def resolve_lookup(rows, expected=None, meaning=None, today=None):
    today = today or date.today()
    matches = [r for r in rows if (r.get("LookupCode") == expected if expected else
               isinstance(r.get("Meaning"), str) and r["Meaning"].casefold() == meaning.casefold())]
    if len(matches) != 1:
        raise ResolutionError("Lookup value is missing or ambiguous.")
    row = matches[0]
    if row.get("EnabledFlag") != "Y" and row.get("EnabledFlag") is not True:
        raise ResolutionError("Lookup value is disabled or enabled evidence is absent.")
    for key, lower in (("StartDateActive", True), ("EndDateActive", False)):
        if row.get(key):
            try:
                boundary = date.fromisoformat(row[key][:10])
            except (ValueError, TypeError):
                raise ResolutionError("Lookup validity date is malformed.") from None
            if (today < boundary if lower else today > boundary):
                raise ResolutionError("Lookup value is outside its active dates.")
    return row["LookupCode"]


class SharedReads:
    # Catalog-local subclasses may add only their documented GET resources.
    read_roots = ()
    business_object = "learningCommunities"

    def access(self, request):
        owner = module("community_catalog_identity", str((AREA / "scripts/catalog_identity.py").relative_to(REPO)))
        return owner.collect(access_request(request, self, ""))
    def __init__(self, project, *, properties=None, token_cache=None):
        self.properties = Path(properties).resolve() if properties else REPO / "core/auth/fusionEnv.properties"
        # Keep identity and REST reads on core's environment-specific cache.
        # Preserve explicit overrides; never resolve the sentinel as a file.
        self.token_cache = (Path(token_cache).resolve()
                            if token_cache and str(token_cache) != "auto" else "auto")
        auth = module("community_shared_auth", "core/auth/fusion-oauth-authentication/scripts/fusion_auth.py")
        props = learning_security.checked_properties(auth.read_properties(self.properties))
        self.host = props.get("restBaseUrl", "").rstrip("/")
        self.environment = props.get("environment")
        if not self.environment or urlsplit(self.host).scheme != "https":
            raise ResolutionError("Configured environment and HTTPS Fusion target are required.")
        self.project = Path(project).resolve()
        self.project.relative_to((REPO / "project").resolve())
        state = json.loads((self.project / "state/project-state.json").read_text(encoding="utf-8"))
        control = state.get("runbook_control", {})
        if control.get("status") != "active" or not control.get("active_runbook_ref"):
            raise ResolutionError("Project requires an active Run Book binding.")
        if control.get("server_url", "").rstrip("/") != self.host:
            raise ResolutionError("Configured target differs from the project's active Run Book.")
        self.runbook_ref = control["active_runbook_ref"]
        self.count = 0
        self.read_lock = threading.RLock()
        self.session_failure = None

    def get(self, path, query=None, binary=False):
        # Core metadata may fetch components concurrently. Serialize auth so a
        # failed session produces one diagnostic instead of multiple login flows.
        with self.read_lock:
            return self._get(path, query, binary)

    def get_bounded(self, path, query=None, *, deadline, clock=time.monotonic):
        """Core-backed uncached GET under a caller's shared monotonic deadline.

        Keeps the existing owning CLI and origin/root checks. The subprocess cap
        also bounds authentication; never refreshes the caller's deadline.
        """
        with self.read_lock:
            self._read_deadline = (deadline, clock)
            try:
                return SharedReads._get(self, path, query)
            finally:
                self._read_deadline = None

    def _get(self, path, query=None, binary=False):
        if self.session_failure:
            raise self.session_failure
        try:
            parsed = urlsplit(path)
            if parsed.scheme or parsed.netloc:
                auth = sys.modules.get("community_shared_auth") or module(
                    "community_shared_auth", "core/auth/fusion-oauth-authentication/scripts/fusion_auth.py")
                # Restrict the core guard to this reader's selected target, not
                # every configured REST host. Transport still uses the core client.
                auth.require_authorized_rest_url({"restBaseUrl": self.host}, path)
                configured = urlsplit(self.host)
                # A missing HTTPS port means 443; an explicit zero does not.
                actual_port = 443 if parsed.port is None else parsed.port
                expected_port = 443 if configured.port is None else configured.port
                if actual_port != expected_port or actual_port == 0:
                    raise ValueError("Different effective port")
        except ValueError:
            raise ResolutionError("Read target must use the configured Fusion HTTPS origin.") from None
        if parsed.fragment or ".." in parsed.path:
            raise ResolutionError("Unsafe read path.")
        allowed = (ROOT, f"/fscmRestApi/resources/{VERSION}/commonLookupsLOV",
                   f"/fscmRestApi/resources/{VERSION}/commonLookups",
                   f"/hcmRestApi/resources/{VERSION}/commonLookupsLOV",
                   "/hcmRestApi/resources/latest/dataLoaderBusinessObjects",
                   f"/fscmRestApi/resources/{VERSION}/profileValues",
                   f"/fscmRestApi/resources/{VERSION}/profileOptions/", "/documents/files/") + self.read_roots
        if not any(parsed.path == p or parsed.path.startswith(p if p.endswith('/') else p + '/') for p in allowed):
            raise ResolutionError("Read path is outside the community validation route.")
        self.count += 1
        if self.count > 100:
            raise ResolutionError("Read budget exhausted; result remains incomplete.")
        # The complete Community Describe is larger/slower than item reads.
        # Allow its Core invocation to finish while retaining a bounded read.
        describe_read = parsed.path == ROOT + "/describe"
        request_timeout, process_timeout = (60, 90) if describe_read else (25, 45)
        bounded = getattr(self, '_read_deadline', None)
        if bounded:
            remaining = bounded[0] - bounded[1]()
            if remaining < 1:
                raise ResolutionError("Read deadline exhausted; result remains incomplete.")
            request_timeout = min(request_timeout, max(1, int(remaining)))
            process_timeout = min(process_timeout, remaining)
        command = [sys.executable, str(REPO / getattr(self, "rest_client", "core/fusion-api/rest-api-client/scripts/fusion_rest_client.py")),
                   parsed.path, "--method", "GET", "--header", "REST-Framework-Version=9", "--raw",
                   "--timeout", str(request_timeout), "--callback-timeout", "25"]
        command.extend(["--properties", str(self.properties)])
        if self.token_cache:
            command.extend(["--token-cache", str(self.token_cache)])
        command.append("--no-open-browser")
        # Use the existing Core authentication workflow. The enclosing process
        # deadline also bounds a login/renewal attempt; late reads stay incomplete.
        if binary:
            command.extend(["--header", "Accept=*/*"])
        params = dict(parse_qsl(parsed.query))
        params.update(query or {})
        for key, value in params.items():
            command.extend(["--query", f"{key}={value}"])
        with tempfile.TemporaryDirectory(prefix="community-read-") as tmp:
            target = Path(tmp) / "response"
            command.extend(["--output", str(target)])
            try:
                run = subprocess.run(command, cwd=REPO, capture_output=True, timeout=process_timeout, check=False)
                if bounded and bounded[1]() >= bounded[0]:
                    raise ResolutionError("Read deadline exhausted; late response is incomplete.")
                if run.returncode or not target.is_file():
                    diagnostic = (run.stdout + run.stderr).decode("utf-8", errors="replace").lower()
                    if "authorization callback" in diagnostic or "oauth" in diagnostic:
                        self.session_failure = ResolutionError("Shared OAuth session requires completed sign-in; callback did not complete. Resume through core authentication.", "auth/authz")
                        raise self.session_failure
                    code = re.search(r"http(?: error)? (\d{3})", diagnostic)
                    if code:
                        raise ResolutionError("Shared GET returned HTTP " + code[1] + "; resolve through the owning shared workflow.", "auth/authz" if code[1] in ("401", "403") else "Fusion API")
                    raise ResolutionError("Shared GET failed; inspect shared authentication, access and target diagnostics.", "transport/environment")
                return target.read_bytes() if binary else json.loads(target.read_text(encoding="utf-8"))
            except (subprocess.TimeoutExpired, UnicodeError, json.JSONDecodeError):
                raise ResolutionError("Shared read timed out or returned invalid content.", "transport/environment") from None

    def pages(self, path, query=None):
        rows = []
        for _ in range(20):
            page = self.get(path, {**(query or {}), "offset": str(len(rows)), "limit": "100"})
            if not isinstance(page, dict) or not isinstance(page.get("items"), list) or type(page.get("hasMore")) is not bool:
                raise ResolutionError("Incomplete collection page.")
            batch = page["items"]
            if any(not isinstance(x, dict) for x in batch) or page.get("offset", len(rows)) != len(rows):
                raise ResolutionError("Invalid collection page.")
            rows.extend(batch)
            if not page["hasMore"]:
                return rows
            if not batch:
                break
        raise ResolutionError("Collection pagination incomplete.")

    def loader(self):
        loader = module("community_loader_metadata", "core/data-loader/scripts/data_loader_metadata.py")
        schema = loader.load_business_object_schema(self.business_object, {"host": self.host, "auth": None},
            allow_aliases=False, getter=lambda url, auth, stage: self.get(url),
            byte_getter=lambda url, auth, stage: self.get(url, binary=True))
        detail = self.get("/hcmRestApi/resources/latest/dataLoaderBusinessObjects/" + str(schema.business_object_id))
        return schema, detail

    def cap(self, number):
        return self._cap_read('retrieve', {'mode': 'exact', 'number': number})

    def cap_named(self, name):
        return self._cap_read('retrieve', {'mode': 'exact', 'name': name})

    def caps(self):
        return self._cap_read('list', {'mode': 'list'})

    def _cap_read(self, operation, selector):
        if not re.fullmatch(r"[A-Za-z0-9_.-]{1,80}", self.environment) and self.environment != self.host:
            raise ResolutionError("CAP owner requires a short configured environment identifier; current shared environment value does not satisfy its input contract. Configuration was preserved.", "transport/environment")
        path = AREA / "manage-catalog-administration-profiles/scripts"
        sys.path.insert(0, str(path))
        cap = module("community_cap_workflow", str((path / "cap_workflow.py").relative_to(REPO)))
        return cap.execute(operation, {**selector, "environment": self.environment,
                          "host": self.host, "confirmed_host": self.host},
                          properties=self.properties, token_cache=self.token_cache)


def validate(request, reads, evidence=None):
    slug, inputs, fields = normalize(request)
    checks, unresolved, warnings = [], [], []
    expected = [{"effect": "creator_manager_assignment", "status": "attempted_after_commit",
                 "person": "Fusion session person", "verification": "separately requested readback",
                 "failure": "Backend catches assignment failure; parent success does not prove manager success."}]
    cap_disposition = {"number": inputs.get("cap_number"), "intent": inputs.get("cap_intent"), "association_written": False}

    def require(ok, message):
        if not ok:
            raise ResolutionError(message)

    def check(name, fn, source, scope="parent"):
        try:
            value = fn()
            detail = {"sha256": fingerprint(value)} if name in ("parent_metadata", "attribute_metadata") else value
            checks.append({"check": name, "status": "passed", "source": source, "scope": scope,
                           **({"evidence": detail} if isinstance(detail, dict) else {})})
            return value
        except Exception as exc:
            message = str(exc) if isinstance(exc, ResolutionError) else "Owner metadata is incomplete or unavailable; inspect the owning workflow."
            if str(exc) == "UCM DAT template did not contain a METADATA section.":
                message = "Registered template has no METADATA section; repair it through the loader owner."
            checks.append({"check": name, "status": "blocked", "source": source, "scope": scope,
                           "message": message, "failure_class": getattr(exc, "failure_class", "input_validation")})
            return None

    def block(name, message, scope="parent"):
        check(name, lambda: require(False, message), "community creation contract", scope)

    def na(name, reason="Outside requested scope"):
        checks.append({"check": name, "status": "not_applicable", "reason": reason})

    def owned(name, verify, scope="parent"):
        def evaluate():
            fact = owner_fact(evidence or {}, name, request, reads)
            verify(fact["facts"])
            return fact
        return check(name, evaluate, OWNERS[name], scope)

    check("intent_and_subtype", lambda: {"task": slug, "learningItemSubType": fields["learningItemSubType"]}, SOURCE_LABEL)
    check("project_target_binding", lambda: {"host": reads.host, "runbook_ref": reads.runbook_ref}, "active project Run Book")
    def authorization():
        owner = module("community_catalog_preflight", str((AREA / "scripts/catalog_preflight.py").relative_to(REPO)))
        bound, observed = reads.access(request)
        require(bound == access_request(request, reads, bound["principal"]), "Access identity/request binding changed")
        if evidence is not None:
            supplied = owner_fact(evidence, "authorization", request, reads)["facts"]
            require(owner.validate_envelope(bound, supplied), "Current exact-operation access audit required; flags are not proof")
            # Identity is obtained by the foundation reader, never from caller flags.
            observed = {**supplied, "identity": observed.get("identity", {}), "scim": observed.get("scim", {})}
        access = owner.assess_access(bound, observed)
        if loaded:
            observed = {**observed, "read_observations": {
                **observed.get("read_observations", {}),
                "loader_registration": owner.loader_observation(observed, *loaded)}}
        else:
            observed = {**observed, "read_failures": [{"requirement": "loader_registration"}]}
        loader = owner.assess_loader_access(bound, observed)
        scope = owner.assess_scope(bound, access)
        findings = [access, loader, scope]
        require(all(c["status"] == "satisfied" or owner.permits_loader_assessment(c) for c in findings),
                "; ".join(c["requirement"] + ": " + c["status"] + ". " + c["next_action"]
                          for c in findings if c["status"] != "satisfied"))
        if owner.permits_loader_assessment(loader):
            warnings.append(loader["next_action"])
        return {"checks": findings, "principal": bound["principal"]}
    payload = check("parent_metadata", lambda: reads.get(ROOT + "/describe"), "live Describe")
    desc = check("parent_resource", lambda: resource(payload, "learningCommunities"), "live Describe") if payload else None
    attrs = check("attribute_metadata", lambda: attributes(desc), "live Describe") if desc else None
    create_ok = False
    loaded = check("loader_template", reads.loader, "core.data-loader exact registration/template resolver")
    if desc:
        def create_method():
            require(any(a.get("method") == "POST" and a.get("name") == "create"
                        for a in desc.get("collection", {}).get("actions", []) if isinstance(a, dict)),
                    "Collection metadata does not advertise create POST.")
            return {"method": "POST", "resource": "learningCommunities"}
        create_ok = check("parent_create", create_method, "live Describe") is not None
    if attrs:
        lookup_describes = {}
        for name, lookup_type in LOOKUPS.items():
            def resolve(name=name, lookup_type=lookup_type):
                path = lookup_path(attrs.get(name, {}))
                if path not in lookup_describes:
                    lookup_metadata(reads.get(path + "/describe"))
                    lookup_describes[path] = True
                rows = reads.pages(path, {"finder": "LookupTypeFinder;LookupType=" + lookup_type})
                if rows and all("EnabledFlag" not in row for row in rows):
                    codes = reads.pages(f"/fscmRestApi/resources/{VERSION}/commonLookups/{lookup_type}/child/lookupCodes")
                    by_code = {row.get("LookupCode"): row for row in codes}
                    require(len(by_code) == len(codes), "Common lookup setup returned duplicate codes.")
                    rows = [{**row, **{k: v for k, v in by_code.get(row.get("LookupCode"), {}).items()
                                      if k in ("EnabledFlag", "StartDateActive", "EndDateActive")}} for row in rows]
                fields[name] = resolve_lookup(rows, fields.get(name), inputs.get("visibility", "Open"))
                return {"lookup_type": lookup_type, "code": fields[name], "path": urlsplit(path).path}
            check(name, resolve, "maintained ResourceLOV + live field/service Describe + " + lookup_type)

        def summary():
            attr = attrs.get("learningItemDescription", {})
            required = attr.get("inputRequired") is True or attr.get("mandatory") is True
            if "summary" not in inputs and not required:
                return {"field": "learningItemDescription", "omitted": True, "source_limit": 4000}
            try:
                limit = min(4000, int(attr.get("maxLength", 4000)))
            except (TypeError, ValueError):
                raise ResolutionError("Target description length metadata is invalid.")
            from community_intake_defaults import summary as default_summary
            text, generated = default_summary(inputs, required=required, limit=limit)
            if text is None:
                if required:
                    unresolved.append({"field": "summary", "reason": "Target requires description and generation is disabled"})
                    raise ResolutionError("Target requires community description; supply a summary or enable generation.")
                return {"field": "learningItemDescription", "omitted": True, "source_limit": 4000}
            require(bool(attr), "Target does not expose learningItemDescription.")
            require(0 < len(text) <= limit, "Description exceeds source or target length limit.")
            fields["learningItemDescription"] = text
            if generated:
                warnings.append("Required description defaults to the supplied title; review the generated text in the load preview.")
            return {"input": "summary", "field": "learningItemDescription", "max_length": limit,
                    "format": "plain text", "generated_from_title": generated, "redwood_ui_binding_verified": False}
        check("summary_mapping", summary, "source description contract + live attributes")
        if inputs.get("require_redwood_summary_equivalence"):
            owned("summary_mapping", lambda f: require(f.get("field") == "learningItemDescription" and
                  f.get("ui_summary_confirmed") is True, "Current Redwood Summary binding needs evidence."), "request")
        if slug == "manage-categories":
            na("contributions", "Category excludes contributions")
        else:
            def contributions():
                require("allowMemberUploads" in attrs, "Target lacks allowMemberUploads; requested intent retained.")
                assessment = {}
                if slug == "manage-topics" and inputs.get("member_contributions") and "contributions" in (evidence or {}).get("checks", {}):
                    fact = owner_fact(evidence or {}, "contributions", request, reads)["facts"]
                    require(fact.get("task") == "manage-topics" and fact.get("field") == "allowMemberUploads" and fact.get("enabled_value") == "Y" and fact.get("supported") is True,
                            "Supplied Topic contribution capability evidence is invalid.")
                elif slug == "manage-topics" and inputs.get("member_contributions"):
                    require(loaded is not None and create_ok, "Topic contributions require current loader metadata and create POST support.")
                    schema, registration = loaded
                    field = "allowMemberUploads"
                    described = [a for a in desc.get("attributes", []) if a.get("name") == field]
                    registered = [a for a in schema.attributes.get("learningCommunities", ()) if a.get("AttributeName") == field]
                    section = schema.sections_by_discriminator.get("learningCommunities")
                    require(section is not None and len(described) == len(registered) == list(section.attribute_names).count(field) == 1,
                            "Topic contributions require one Describe attribute, registered attribute and template column.")
                    require(described[0].get("type") == "string" and described[0].get("updatable") is True
                            and described[0].get("allowChanges") in (None, "always", "inCreate"),
                            "Topic contribution field is not writable on create.")
                    assessment = {"status": "assessed", "source": "references/topic-contribution-assessment.md",
                                  "metadata_fingerprint": loader_fingerprint(schema, registration),
                                  "describe_fingerprint": fingerprint(payload), "runtime_mapping_verified": False}
                    warnings.append("Topic contribution create mapping assessed from current metadata and maintained source; verify the approved load and exact parent readback.")
                fields["allowMemberUploads"] = "Y" if inputs.get("member_contributions") else "N"
                return {"field": "allowMemberUploads", "value": fields["allowMemberUploads"], **assessment}
            check("contributions", contributions, "source Official Community Y/N contract; conditional Topic capability")

        def complete_fields():
            # The parent API renamed its bind-backed administrator context.
            # Select from root Describe only; child attributes are independent.
            contexts = [name for name in ("persona", "dataSecurityPrivilege") if name in attrs]
            require(len(contexts) == 1, "Expected one parent administrative context field: persona or dataSecurityPrivilege.")
            context = contexts[0]
            if context != "persona":
                fields[context] = fields.pop("persona")
            require(attrs[context].get("allowChanges") in (None, "always", "inCreate"),
                    "Administrative context is not writable on create: " + context)
            names = {"learningItemType", "learningItemSubType", "learningItemStatus", "learningItemTitle", "learningItemVisibility", context}
            if "summary" in inputs:
                names.add("learningItemDescription")
            if slug != "manage-categories":
                names.add("allowMemberUploads")
            require(names <= fields.keys(), "Intended payload is incomplete; unresolved fields must not receive a partial pass.")
            for name, value in fields.items():
                attr = attrs.get(name, {})
                require(attr.get("updatable") is True and attr.get("type") == "string" and isinstance(value, str),
                        "Writable string create metadata is unresolved for " + name)
                if attr.get("maxLength") is not None:
                    try:
                        limit = int(attr["maxLength"])
                    except (TypeError, ValueError):
                        raise ResolutionError("Invalid length metadata for " + name)
                    require(limit > 0 and len(value) <= limit, "Value exceeds target length for " + name)
            return {"complete_payload": True, "fields": list(fields)}
        complete = check("writable_fields", complete_fields, "complete intended payload + live Describe")

        def required():
            generated = sorted(n for n in attrs if n in SERVER_GENERATED)
            missing = [n for n, a in attrs.items() if (a.get("mandatory") is True or a.get("inputRequired") is True)
                       and n not in fields and n not in SERVER_GENERATED and a.get("defaultValue") is None]
            require(not missing, "Unresolved create-required attributes: " + ", ".join(missing))
            return {"server_generated": generated, "required_attributes_reviewed": True}
        check("required_fields", required, "named entity/framework defaults + target create attributes")
    else:
        complete = None
        block("writable_fields", "Parent attribute metadata unavailable; complete payload cannot be validated.")

    check("authorization", authorization, "catalog-local access assessment; Fusion enforces approved loader operations")
    if loaded:
        schema, registration = loaded
        def loader_fields():
            require(bool(complete), "Complete intended payload must pass writable-field validation first.")
            section = schema.sections_by_discriminator.get("learningCommunities")
            require(section is not None and set(fields) | {"RestAction"} <= set(section.attribute_names),
                    "Template must contain every intended field and RestAction.")
            return {"registration_id": str(schema.business_object_id), "metadata_fingerprint": loader_fingerprint(schema, registration),
                    "complete_payload": True}
        check("loader_field_mapping", loader_fields, "core.data-loader template")
        def loader_create():
            require(create_ok, "Parent POST support is unconfirmed.")
            contract = module("community_loader_contract", str((AREA / "scripts/community_registration_contract.py").relative_to(REPO)))
            try:
                result = contract.resolve_parent_post(schema, registration, "learningCommunities", "ORA_HCM_REST")
            except ValueError as exc:
                raise ResolutionError(str(exc)) from None
            return {**result, "metadata_fingerprint": loader_fingerprint(schema, registration)}
        check("loader_create", loader_create, "core.data-loader registration/component contract + live parent POST")

    # UI discovery is informational for a REST parent create. It is not a synthetic backend prerequisite.
    profile = "ORA_WLF_COMMUNITIES_REDWOOD_ENABLED" if slug == "manage-official-communities" else "ORA_WLF_CATG_TOP_REDWOOD_ENABLED"
    try:
        rows = reads.pages(f"/fscmRestApi/resources/{VERSION}/profileValues", {"q": "ProfileOptionName='" + profile + "'"})
        checks.append({"check": "community_surface", "status": "not_applicable", "scope": "ui",
                       "reason": "UI readiness is not established as a REST parent prerequisite",
                       "evidence": {"profile": profile, "observations": [{"value": r.get("ProfileOptionValue")} for r in rows]}})
    except Exception:
        warnings.append("UI profile discovery unavailable; no backend create dependency was inferred.")
    if inputs.get("unified_listing"):
        block("unified_listing", "Unified listing administration needs its separate profile/access assessment.", "request")

    if inputs.get("cap_number"):
        def cap_read():
            result = reads.cap(inputs["cap_number"])
            matches = result.get("matches", [])
            require(result.get("status") == "matched" and result.get("pagination_completed") is True and len(matches) == 1
                    and matches[0].get("learningCatalogProfileNumber") == inputs["cap_number"], "CAP must resolve to one complete exact match.")
            return {k: matches[0].get(k) for k in ("learningCatalogProfileNumber", "status", "processingStatus", "visibility")}
        cap = check("cap_identity", cap_read, "integrated CAP read workflow", "request")
        cap_disposition["observation"] = cap
        intent = inputs.get("cap_intent")
        if intent is None:
            unresolved.append({"field": "cap_intent", "choices": ["administration_context", "association"],
                               "reason": "Clarify context-only versus explicit CAP association; number retained."})
            block("cap_intent", "Is the supplied CAP administration context or a required association?", "request")
        elif intent == "association":
            block("cap_association", "No supported CAP parent assignment is established; AccessPermissionId is not CAP. Keep association requested.", "request")
        else:
            na("cap_association", "Context only; no CAP association will be written or management access asserted")
            na("cap_usability", "CAP reconciliation is not a basic parent-create dependency")
    else:
        na("cap_identity")

    def dff():
        owner = module("community_dff_metadata", str((AREA / "scripts/community_dff_assessment.py").relative_to(REPO)))
        try:
            result = owner.assess(payload, "learningCommunities", "learningItemDFF", inputs.get("custom_fields", {}),
                                 inherited_fields=("LearningItemId", "LearningItemType", "EffectiveStartDate", "EffectiveEndDate"))
        except ValueError as exc:
            raise ResolutionError(str(exc)) from None
        for segment in result["missing_required"]:
            unresolved.append({"field": "custom_fields." + segment, "reason": "Deployed DFF metadata requires a value"})
        require(not result["missing_required"], "Target-required DFF values are missing: " + ", ".join(result["missing_required"]))
        require(not inputs.get("custom_fields"), "Supplied DFF values need the separately mapped child artifact; values retained.")
        return result
    check("required_custom_fields", dff, "deployed resource Describe through DFF metadata owner")
    na("child_operations")
    blockers = [c for c in checks if c["status"] == "blocked"]
    parent_ready = not any(c.get("scope", "parent") == "parent" for c in blockers)
    now = datetime.now(timezone.utc)
    return {"task_code": TASKS[slug][1], "task_name": TASKS[slug][0], "operation": "create", "host": reads.host,
            "environment": reads.environment, "runbook_ref": reads.runbook_ref,
            "status": "blocked" if blockers else "ready_for_preparation", "parent_creation_ready": parent_ready,
            "full_request_ready": not blockers, "resolved_fields": fields, "retained_inputs": inputs,
            "checks": checks, "blockers": blockers, "unresolved_inputs": unresolved, "warnings": warnings,
            "expected_effects": expected, "cap_disposition": cap_disposition, "write_eligible": False, "side_effects": [],
            "source_contract": "references/community-create-contract.md", "source_label": SOURCE_LABEL,
            "contract_fingerprint": contract_fingerprint(), "request_fingerprint": fingerprint(request),
            "checked_at": now.isoformat(), "expires_at": (now + timedelta(minutes=15)).isoformat(),
            "next_step": "Resolve only listed blockers; retained business inputs are unchanged." if blockers else
                         "Prepare through community_create_handoff; no approval, upload or initiation is authorized."}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--execute-read", action="store_true")
    parser.add_argument("--no-proxy", action="store_true")
    parser.add_argument("--owner-evidence", type=Path, help="Independently reviewed, target-bound owner assessment; never a write approval")
    args = parser.parse_args(argv)
    request = json.loads(args.request.read_text(encoding="utf-8"))
    slug, inputs, fields = normalize(request)
    if not args.execute_read:
        result = {"status": "normalized", "task_code": TASKS[slug][1], "resolved_fields": fields,
                  "retained_inputs": inputs, "write_eligible": False, "live_validated": False}
    else:
        planner = module("community_rule_planner", "pillars/hcm/learning-management/learning-management-common/scripts/rule_execution_plan.py")
        plan = planner.build_plan(AREA, TASKS[slug][0])
        if plan.get("validation", {}).get("status") != "ready":
            raise ResolutionError("Task graph is stale or not ready; correct the released registry before live validation.")
        evidence = json.loads(args.owner_evidence.read_text(encoding="utf-8")) if args.owner_evidence else None
        identity = module("community_proxy_policy", str((AREA / "scripts/catalog_identity.py").relative_to(REPO)))
        with identity.proxy_policy(args.no_proxy):
            result = validate(request, SharedReads(args.project_root), evidence)
    print(json.dumps(result, indent=2))
    return 2 if result["status"] == "blocked" else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ResolutionError, ValueError, OSError):
        print(json.dumps({"status": "blocked", "failure_class": "input_validation",
                          "message": "Request, project binding or task graph is invalid; validate local inputs before reads.", "write_eligible": False}))
        sys.exit(2)
