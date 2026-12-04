"""Capture complete set-aware evidence through the workflow-selected core GET client."""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib
import json
from pathlib import Path
import subprocess
import sys
import time

from assemble_lookup_evidence import assemble, collection, links, origin
from workbook_intake import IntakeError, TYPE, require

RESOURCE = '/fscmRestApi/resources/11.13.18.05/'


class CaptureError(ValueError):
    def __init__(self, failure_class, message):
        self.failure_class = failure_class
        super().__init__(message)


def _core_modules(repo):
    """Load the selected checkout's public authentication and REST providers."""
    modules = []
    for name, relative in (
        ('fusion_auth', 'core/auth/fusion-oauth-authentication/scripts/fusion_auth.py'),
        ('rest_client_common', 'core/fusion-api/rest-api-client/scripts/rest_client_common.py'),
    ):
        path = repo / relative
        previous = sys.path[:]
        sys.path.insert(0, str(path.parent))
        try:
            module = importlib.import_module(name)
        finally:
            sys.path[:] = previous
        require(Path(module.__file__).resolve() == path.resolve(),
                'Core lookup provider differs from the selected repository')
        modules.append(module)
    return tuple(modules)


def core_get(repo, environment, base_url):
    """Bind every lookup GET and auth retry to one in-memory selected profile."""
    properties = repo / 'core/auth/fusionEnv.properties'
    profile_hash = hashlib.sha256(properties.read_bytes()).hexdigest()
    auth, common = _core_modules(repo)

    def unchanged():
        try:
            same = hashlib.sha256(properties.read_bytes()).hexdigest() == profile_hash
        except OSError:
            same = False
        if not same:
            raise CaptureError('input_validation', 'Configured environment changed during capture')

    props = auth.read_properties(properties)
    unchanged()
    require(props.get('environment', '').upper() == environment.upper()
            and origin(props.get('restBaseUrl', '')) == origin(base_url),
            'Configured environment differs from target')
    # No subprocess may reread mutable default properties. Core receives this
    # exact snapshot for URL authorization, cache selection, login and retries.
    scoped = common.props_with_scope_property(props, 'scope')
    access_token = None

    def get(endpoint, query, path, remaining):
        nonlocal access_token
        deadline = time.monotonic() + remaining

        def timeout():
            value = min(60, deadline - time.monotonic())
            if value <= 0:
                raise CaptureError('process_timeout', 'Lookup request exceeded its remaining capture budget')
            return value

        unchanged()
        # Core validates absolute/relative destinations before authentication.
        url = common.build_url(scoped, endpoint, query)
        unchanged()
        for attempt in range(2):
            if access_token is None or attempt:
                unchanged()
                callback_timeout = max(1, int(timeout()))
                try:
                    access_token = auth.get_access_token(
                        scoped, token_cache='auto', open_browser=False,
                        callback_timeout=callback_timeout, force_login=bool(attempt))
                except Exception:
                    raise CaptureError('auth_authz', 'Core lookup authentication failed; no complete evidence emitted') from None
            unchanged()
            try:
                content, headers, status = common.request_bytes(
                    scoped, url, method='GET', access_token=access_token,
                    headers={'REST-Framework-Version': '9'}, json_body=None, timeout=timeout())
                break
            except auth.FusionHttpError as error:
                unchanged()
                if not attempt and error.status_code in (401, 403):
                    continue
                raise CaptureError('auth_authz' if error.status_code in (401, 403) else 'fusion_api',
                                   'Core lookup GET failed with HTTP ' + str(error.status_code)) from None
        unchanged()
        timeout()
        require(status == 200, 'Core lookup GET did not return HTTP 200')
        with Path(path).open('xb') as stream:
            stream.write(content)

    return get


def capture(directory, environment, base_url, selected_sets, get, *, bind_parent_view=False):
    """get(endpoint, query, destination, remaining_seconds) delegates only GET to core."""
    require((selected_sets or bind_parent_view) and len(selected_sets) == len(set(selected_sets)),
            'Distinct selected sets required for code work; label-only capture requires bind-parent-view')
    origin(base_url)
    directory = Path(directory)
    require(not directory.exists() and not directory.is_symlink(), 'Capture requires a new output directory')
    directory.mkdir(parents=True)
    started = datetime.now(timezone.utc).isoformat()
    deadline = time.monotonic() + 300
    audit = dict(status='capturing', environment=environment, base_url=base_url,
                 captured_at=started, method='GET', requests=[])
    sources = []

    def read(name, endpoint, query):
        remaining = deadline - time.monotonic()
        require(remaining > 0, 'Lookup capture exceeded 300 seconds')
        path = directory / (name + '.json')
        entry = dict(endpoint=endpoint, query=query, response_path=str(path.resolve()))
        audit['requests'].append(entry)
        get(endpoint, query, path, min(60, remaining))
        raw = path.read_bytes()
        entry['sha256'] = hashlib.sha256(raw).hexdigest()
        sources.append(dict(path=str(path.resolve()), sha256=entry['sha256']))
        return json.loads(raw)

    def pages(name, endpoint, query):
        result, offset = [], 0
        for index in range(50):
            page = read(name + '-' + str(index), endpoint,
                        dict(query, limit='500', offset=str(offset)))
            require(isinstance(page, dict) and isinstance(page.get('items'), list), 'Malformed collection')
            count = len(page['items'])
            require(type(page.get('count')) is int and page['count'] == count
                    and type(page.get('offset')) is int and page['offset'] == offset
                    and type(page.get('hasMore')) is bool, 'Invalid page count, offset or continuation')
            links(page, base_url)
            result.append(page)
            if page['hasMore'] is False:
                collection(result, base_url)
                return result
            require(count > 0, 'Non-advancing lookup page')
            offset += count
        raise IntakeError('Lookup capture exceeded 50 pages per collection')

    try:
        description = read('describe', RESOURCE + 'genericLookups/describe', {})
        parents = pages('parents', RESOURCE + 'genericLookups', dict(q="LookupType='" + TYPE + "'"))
        parent_rows = collection(parents, base_url)
        require(len(parent_rows) == 1 and parent_rows[0].get('LookupType') == TYPE,
                'Fixed lookup type missing or ambiguous')
        view_binding = None
        if bind_parent_view:
            view = parent_rows[0].get('ViewApplicationId')
            require(not isinstance(view,bool) and isinstance(view,(str,int))
                    and str(view).isascii() and str(view).isdigit(), 'Actual lookup view is required')
            finder = 'LookupTypeFinder;LookupType='+TYPE+',ViewApplicationId='+str(view)
            selected = pages('view-parents', RESOURCE+'genericLookups', dict(finder=finder))
            selected_rows = collection(selected,base_url)
            require(len(selected_rows)==1 and selected_rows[0].get('LookupType')==TYPE
                    and str(selected_rows[0].get('ViewApplicationId'))==str(view),
                    'The explicit lookup view did not resolve the fixed parent')
            for field in ('LookupType','ViewApplicationId','ModuleId','CustomizationLevel','Meaning','Description'):
                require(selected_rows[0].get(field)==parent_rows[0].get(field), 'Parent changed during view resolution')
            view_binding = dict(finder=finder,view_application_id=str(view))
        child = [link for link in links(parent_rows[0], base_url)
                 if link.get('rel') == 'child' and link.get('name') == 'lookupCodes']
        require(len(child) == 1, 'Missing or ambiguous lookupCodes child link')
        # Retrieve the complete independent set catalog so additional observed
        # SetIds can be resolved without guessing from the selected set.
        sets = pages('sets', RESOURCE + 'setIdSets', {})
        codes = pages('codes', child[0]['href'], dict(expand='lookupsDFF'))
        result = assemble(description, parents, sets, codes, selected_sets, environment, base_url, started)
        result['source_artifacts'] = sources
        if view_binding is not None:
            result['view_binding']=view_binding
        (directory / 'lookup-evidence.json').write_text(json.dumps(result, indent=2) + '\n')
        audit.update(status='succeeded', code_count=len(result['checks']['codes']['rows']),
                     evidence_path=str((directory / 'lookup-evidence.json').resolve()))
        return result
    except Exception as exc:
        failure = getattr(exc, 'failure_class',
                          'process_timeout' if isinstance(exc, subprocess.TimeoutExpired)
                          else 'input_validation' if isinstance(exc, ValueError)
                          else 'transport_environment')
        audit.update(status='blocked', failure_class=failure,
                     message='Capture failed; inspect retained response files. No complete lookup evidence was emitted.')
        raise
    finally:
        (directory / 'capture-audit.json').write_text(json.dumps(audit, indent=2) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--environment', required=True)
    parser.add_argument('--base-url', required=True)
    parser.add_argument('--set-code', action='append', default=[])
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--bind-parent-view', action='store_true',
                        help='Required for label preparation: independently resolve the actual lookup view.')
    args = parser.parse_args()
    try:
        repo = Path(__file__).resolve().parents[6]
        project = args.project.resolve()
        require(project.parent == repo / 'project' and project.name != '_template', 'Existing project required')
        state = json.loads((project / 'state/project-state.json').read_text())
        require(state['project_id'] == project.name, 'Project identity mismatch')
        output = args.output.resolve()
        require(output.is_relative_to(project / 'exports') and not output.exists(), 'New project exports directory required')
        get = core_get(repo, args.environment, args.base_url)
        plan = dict(status='DRY_RUN', environment=args.environment, output=str(output), method='GET',
                    route='core.fusion-api.apps-common.lookups -> core.fusion-api.rest-api-client',
                    collections=['fixed parent', 'complete reference sets', 'returned lookupCodes child expanded with lookupsDFF'],
                    timeout_seconds=300, candidate_ready=False,bind_parent_view=args.bind_parent_view)
        if args.dry_run:
            print(json.dumps(plan)); return 0

        result = capture(output, args.environment, args.base_url, args.set_code, get,
                         bind_parent_view=args.bind_parent_view)
        print(json.dumps(dict(status='CAPTURED', code_count=len(result['checks']['codes']['rows']),
                              evidence=str(output / 'lookup-evidence.json'), candidate_ready=False)))
        return 0
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        print(json.dumps(dict(status='BLOCKED', message='Lookup capture failed; check project/configuration and retained capture-audit.json. No candidate or import was generated.')))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
