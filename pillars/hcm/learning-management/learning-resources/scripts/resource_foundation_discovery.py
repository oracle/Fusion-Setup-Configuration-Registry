"""Shared read-only discovery for Learning resource creation and maintenance."""
import contextlib
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import urllib.parse
import classroom_workflow as shared
import foundation_assessment as foundation
import learning_resources_access_assessment as access
import learning_resources_security as security
import learning_resource_sets as resource_sets


def require(condition, message):
    if not condition:
        raise ValueError(message)


def now():
    return datetime.now(timezone.utc).isoformat()


class Providers:
    def __init__(self, state, directory):
        self.state, self.directory = state, Path(directory)
        self.config = shared.CoreServices(state, directory).config()

    def get(self, path, query=None, allow404=False):
        url = self.state['target'] + path
        if query:
            url += '?' + urllib.parse.urlencode(query)
        try:
            body = shared.transport.get_json(url, self.config['auth'], stage='resource-update-foundation-read')
            require(path == resource_sets.SETS_PATH or not isinstance(body, dict) or body.get('hasMore') is not True,
                    'Foundation response is incomplete; use its declared paginated provider')
            return {'httpStatus': 200, 'body': body, 'observedAt': now()}
        except shared.loader.DataLoadError as error:
            if not allow404 or error.http_status != 404:
                raise
            return {'httpStatus': 404, 'body': None, 'observedAt': now()}

    def security(self, resource, row_id, visibility=None):
        args = ['--properties', self.state['properties'], '--environment', self.state['environment'],
                '--token-cache', 'auto', '--no-open-browser', '--resource-type', resource,
                '--row-id', row_id]
        if visibility:
            path = self.directory / 'row-visibility.json'
            shared.write(path, visibility)
            args += ['--row-visibility', str(path)]
            if resource != 'learningInstructors':
                args += ['--contact-row-id', row_id]
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            security.main(args)
        value = json.loads(stream.getvalue())
        require(value.get('roleAccess', {}).get('principal', {}).get('userName') == self.state.get('principal', value.get('roleAccess', {}).get('principal', {}).get('userName')),
                'Authenticated principal changed; restart with fresh login evidence')
        return value


def discover_prerequisites(state, resource, row_id, directory, *, providers=None, visibility=None, discovery=False, allow_configured_dff=False):
    """Discovery may defer person/location row checks; execution may not."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    provider = providers or Providers(state, directory)
    cutoff = getattr(provider, 'observed_after', None) or now()
    records = {}
    def save(name, value):
        records[name] = value
        shared.write(directory / (name + '.json'), value)
        return value
    if visibility:
        save('row-visibility', visibility)
    security_result = save('security', provider.security(resource, row_id, visibility))
    roles, scope = security_result['roleAccess'], security_result['dataRoleAccess']
    require(roles.get('principal', {}).get('userName') == state.get('principal', roles.get('principal', {}).get('userName')),
            'Authenticated principal changed; restart with fresh login evidence')
    require(roles['outcome'] == 'satisfied', 'Learning Resource functional privileges are not verified')
    composite = save('access', access.compose(roles, scope, target=state['target'],
        resource_type=resource, row_ids=[row_id], observed_after=cutoff))
    deferred = discovery and foundation.pending_person_visibility_only(composite)
    require(composite['outcome'] == 'satisfied' or deferred,
            'Current resource-specific access assessment did not pass')
    describe = save('describe', provider.get('/hcmRestApi/resources/11.13.18.05/' + resource + '/describe'))
    dff = describe['body']['Resources'][resource]['children']['resourcesDFF']
    custom = [a for a in dff['attributes'] if a['name'] not in
              {'ResourceId', 'ResourceType', '__FLEX_Context_DisplayValue'}]
    require(allow_configured_dff or all(a.get('mandatory') is False and not a.get('hasDefaultValueExpression', False) for a in custom),
            'Required/defaulted DFF configuration needs its declared provider validation; no automatic exemption')
    set_decision = resource_sets.assess(provider.get)
    save('set-decision', resource_sets.evidence(set_decision, target=state['target'],
        scope=state['environment'], principal=roles['principal'],
        observed_at=provider.observed_at('set_filtering') if hasattr(provider, 'observed_at') else now()))
    require(set_decision['outcome'] == 'satisfied', set_decision['message'])
    if set_decision['enabled']:
        choices = save('accessible-sets', resource_sets.list_sets(provider.get))
        try:
            resource_sets.require_accessible_sets(choices, target=state['target'],
                principal=roles['principal'], privilege_evidence=roles)
        except resource_sets.SetAccessBlocked as error:
            save('set-access-recovery', error.recovery)
            raise
    base = '/fscmRestApi/resources/11.13.18.05/'
    profile = 'ORA_WLF_LEARN_ADMIN_RESOURCES_VBCS_ENABLED'
    save('redwood-definition', provider.get(base + 'profileOptions/' + profile))
    effective = save('redwood-effective', provider.get(base + 'profileValues',
        {'finder': 'ProfileOptionNameFinder;ProfileOptionName=' + profile, 'onlyData': 'true', 'limit': 100}))
    levels = dict(site=None, user=None, product=None)
    if foundation.complete_profile_items(effective) == []:
        levels = {kind: save('redwood-' + kind, provider.get(base + 'profileOptions/' + profile + '/child/' +
                  kind + 'ProfileOptionValues', {'onlyData': 'true', 'limit': 100})) for kind in levels}
    decision = save('redwood-decision', foundation.redwood_profile_decision(effective=effective,
        principal=roles['principal'], **levels))
    require(decision['outcome'] in {'satisfied', 'advisory'}, 'Redwood configuration is unverified')
    return provider, cutoff, records
