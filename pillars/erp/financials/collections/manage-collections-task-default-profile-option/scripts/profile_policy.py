"""Task-owned, offline value policy; Core remains the sole service executor.

Evidence arguments are trusted workflow observations, never end-user assertions.
They are not an authentication, privilege or execution-approval mechanism.
Do not persist prepared requests or protected provider observations.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import json
import re
from urllib.parse import quote, unquote

TASK_CODE = 'IEX_MANAGE_COLLECTIONS_TASK_DEFAULT_PROFILE_OPTION'
BASE = '/fscmRestApi/resources/11.13.18.05'
CHILDREN = {'SITE': 'siteProfileOptionValues', 'PRODUCT': 'productProfileOptionValues', 'USER': 'userProfileOptionValues'}


class ProfilePolicyError(ValueError):
    """The exact task request lacks a supported, unambiguous contract."""


def _text(value):
    if (not isinstance(value, str) or not value or value != value.strip()
            or any(ord(c) < 32 or ord(c) == 127 for c in value)):
        raise ProfilePolicyError('An explicit unambiguous value is required.')
    return value


def _key(value):
    value = _text(value)
    if value in {'.', '..'} or any(c in value for c in '/\\?#%'):
        raise ProfilePolicyError('A scope identity must be one exact resource key.')
    return quote(value, safe='')


def _canonical_key(value):
    try:
        return _key(unquote(value)) == value
    except ProfilePolicyError:
        return False


def profile_parent(profile):
    """Build one exact profile resource key; never accept a path or URL."""
    return BASE + '/profileOptions/' + _key(profile)


@dataclass(frozen=True)
class ValueContract:
    """Optional evidence-backed business restriction on a supplied value.

    This is not a universal profile-domain prerequisite or service acceptance
    proof. Without a local restriction, preserve the explicit string for Core
    handoff; Fusion owns profile-specific value validation. Never execute SQL.
    """
    source: str
    allowed_values: tuple[str, ...]

    def validate(self, value):
        _text(self.source)
        if (not isinstance(self.allowed_values, tuple) or not self.allowed_values
                or any(not isinstance(v, str) or not v for v in self.allowed_values)
                or value not in self.allowed_values):
            raise ProfilePolicyError('The requested value lacks a qualified value contract.')


@dataclass(frozen=True)
class PreparedRequest:
    method: str
    endpoint: str
    body_json: str
    profile: str
    _used: list = field(default_factory=list, compare=False, repr=False)

    def consume(self):
        if self._used:
            raise ProfilePolicyError('Prepare a fresh request after fresh state and approval; never replay.')
        self._used.append(True)


def prepare(request, definition, state, *, value_contract=None, user_guid=None):
    """Prepare one configured-value set from fresh, exact Core read evidence.

    Definition/state identity and complete reads are mandatory. These shapes
    are a task-local normalized evidence interface, not invented Fusion fields.
    Core still independently validates its actual service metadata and keys.
    """
    if not isinstance(request, dict) or set(request) - {'task_code', 'profile', 'operation', 'level', 'scope', 'value'}:
        raise ProfilePolicyError('Only task identity, operation, scope and value inputs are accepted.')
    if request.get('task_code') != TASK_CODE:
        raise ProfilePolicyError('Select the exact Collections profile task.')
    profile = _text(request.get('profile'))
    parent = profile_parent(profile)
    operation = request.get('operation')
    if operation not in {'set', 'create', 'update'}:
        raise ProfilePolicyError('Only set/create/update of configured values is supported.')
    level = request.get('level')
    if level not in CHILDREN:
        raise ProfilePolicyError('Supply an explicit supported configured level.')
    scope = request.get('scope')
    if level == 'SITE' and scope != 'SITE':
        raise ProfilePolicyError('Site scope must identify the Core SITE item.')
    if level == 'PRODUCT' and scope != 'IEX':
        raise ProfilePolicyError('This wrapper only permits the Collections product context.')
    scope_key = _key(scope)
    value = _text(request.get('value'))
    if value_contract is not None:
        if not isinstance(value_contract, ValueContract):
            raise ProfilePolicyError('An explicit business restriction must use the reviewed contract.')
        value_contract.validate(value)
    # No inferred finite list, numeric range or prior-write-success prerequisite.
    # Core/Fusion validates the preserved value on the approved operation.
    if (not isinstance(definition, dict) or definition.get('ProfileOptionName') != profile
            or definition.get('ApplicationShortName') != 'IEX'):
        raise ProfilePolicyError('Core must resolve the exact Collections definition.')
    expansion = definition.get('profileOptionLevels')
    # Native expansions can carry a collection wrapper; require completion.
    if isinstance(expansion, dict) and expansion.get('hasMore') is False:
        expansion = expansion.get('items')
    if not isinstance(expansion, list):
        raise ProfilePolicyError('Fresh expanded level capability evidence is required.')
    matches = [x for x in expansion if isinstance(x, dict) and x.get('LevelName') == level]
    if len(matches) != 1 or any(matches[0].get(k) != 'Y' for k in ('EnabledFlag','UpdateableFlag')):
        raise ProfilePolicyError('The selected level is not uniquely enabled and updateable.')
    if (not isinstance(state, dict) or state.get('profile') != profile
            or state.get('level') != level or state.get('scope') != scope
            or state.get('complete') is not True or not isinstance(state.get('items'), list)):
        raise ProfilePolicyError('Read the complete exact configured scope before preparing a write.')
    items = state['items']
    if len(items) > 1 or any(not isinstance(item,dict) for item in items):
        raise ProfilePolicyError('The selected assignment is ambiguous.')
    if operation == 'create' and items or operation == 'update' and not items:
        raise ProfilePolicyError('Fresh state does not satisfy the explicit operation restriction.')
    collection = parent + '/child/' + CHILDREN[level]
    body = {'ProfileOptionValue': value}
    if items:
        item = items[0]
        identity_field = {'SITE': 'LevelValue', 'PRODUCT': 'LevelValue', 'USER': 'UserName'}[level]
        if item.get(identity_field) != scope or 'ProfileOptionValue' not in item:
            raise ProfilePolicyError('The configured assignment does not match the exact scope.')
        if item['ProfileOptionValue'] == value:
            return None
        item_key = scope_key
        if level == 'USER':
            # LevelValue is the stored GUID, not proof of the exposed item URI.
            # Core must validate the fresh self link against the selected origin
            # and supply its relative endpoint for this exact selected UserName.
            native_guid = _text(state.get('item_key'))
            if item.get('LevelValue') != native_guid:
                raise ProfilePolicyError('The Core USER identity differs from its native scoped record.')
            endpoint = _text(state.get('item_endpoint'))
            if endpoint != collection + '/' + scope_key:
                raise ProfilePolicyError('The Core USER item endpoint differs from the exact selected account.')
        else:
            endpoint = collection + '/' + item_key
        method = 'PATCH'
    else:
        method, endpoint = 'POST', collection
        if level == 'PRODUCT':
            body['LevelValue'] = scope
        elif level == 'USER':
            if (not isinstance(user_guid, dict) or user_guid.get('UserName') != scope
                    or user_guid.get('complete') is not True):
                raise ProfilePolicyError('Resolve exactly one Core user GUID before User creation.')
            body['LevelValue'] = _text(user_guid.get('UserGuid'))
            body['UserName'] = scope
    return PreparedRequest(method, endpoint, json.dumps(body, sort_keys=True), profile)


def _unique(pairs):
    result = {}
    for key,value in pairs:
        if key in result:
            raise ProfilePolicyError('Duplicate body fields are invalid.')
        result[key] = value
    return result


def validate_invocation(args, prepared=None):
    """Reject arbitrary REST routes and any divergence from the prepared effect."""
    if args.body_file or args.output or args.header or args.auth_code or args.scim_only:
        raise ProfilePolicyError('Alternate payload/header/output/auth routes are not accepted.')
    if args.method == 'GET':
        if prepared is not None or args.body:
            raise ProfilePolicyError('Reads cannot carry a mutation payload.')
        endpoint = _text(args.endpoint)
        # Core definition discovery establishes ownership for the requested
        # profile; the workflow must confirm IEX/task membership before values.
        root = BASE + '/profileOptions/'
        valid = False
        if endpoint.startswith(root):
            key, separator, tail = endpoint[len(root):].partition('/')
            if _canonical_key(key):
                valid = not separator
                for child in CHILDREN.values():
                    collection = 'child/' + child
                    valid |= tail == collection or (tail.startswith(collection+'/') and _canonical_key(tail[len(collection)+1:]))
        valid |= bool(re.fullmatch(re.escape(BASE)+r'/profileUsers/[A-Za-z0-9_@.\-]+',endpoint))
        valid |= endpoint == BASE+'/profileValues' or bool(re.fullmatch(re.escape(BASE)+r'/profileValues/[A-Za-z0-9_\-]+',endpoint))
        if not valid:
            raise ProfilePolicyError('The read is outside the declared Core profile route.')
        queries = args.query or []
        # Only standard numeric pagination of the declared read-only collection;
        # no arbitrary finder/filter, alternate endpoint or mutation query.
        if endpoint == BASE+'/profileValues':
            seen = set()
            for query in queries:
                match = re.fullmatch(r'(offset|limit)=(0|[1-9][0-9]*)', query)
                if not match or match[1] in seen or (match[1] == 'limit' and match[2] == '0'):
                    raise ProfilePolicyError('Effective collection accepts unique numeric offset/positive limit only.')
                seen.add(match[1])
        elif any(q != 'expand=profileOptionLevels' for q in queries):
            raise ProfilePolicyError('Use exact resource identities; unreviewed read queries are not accepted.')
        return
    if not isinstance(prepared, PreparedRequest) or args.method not in {'POST','PATCH'} or args.query:
        raise ProfilePolicyError('A write requires one exact prepared value-only request.')
    parent = profile_parent(prepared.profile)
    allowed = [parent+'/child/'+child for child in CHILDREN.values()]
    if args.method == 'POST':
        valid = args.endpoint in allowed
    else:
        valid = any(args.endpoint.startswith(path+'/') and _canonical_key(args.endpoint[len(path)+1:]) for path in allowed)
    if not valid:
        raise ProfilePolicyError('Definition and level mutations are outside this task.')
    if prepared._used or args.method != prepared.method or args.endpoint != prepared.endpoint:
        raise ProfilePolicyError('The request differs from the prepared operation or has already been used.')
    try:
        actual = json.loads(args.body or '', object_pairs_hook=_unique)
        expected = json.loads(prepared.body_json)
    except (ValueError,TypeError):
        raise ProfilePolicyError('The prepared request body is invalid.') from None
    fields = {'ProfileOptionValue'}
    if args.method == 'POST' and not args.endpoint.endswith('/siteProfileOptionValues'):
        fields.add('LevelValue')
        if args.endpoint.endswith('/userProfileOptionValues'):
            fields.add('UserName')
    if not isinstance(actual, dict) or set(actual) != fields or any(not isinstance(v,str) or not v for v in actual.values()):
        raise ProfilePolicyError('Only configured value and required create identity fields are accepted.')
    if actual != expected:
        raise ProfilePolicyError('The request body differs from the prepared value change.')
