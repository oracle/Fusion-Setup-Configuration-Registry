"""Events CLI adapter: Core owns REST/auth; login output stays on stderr."""
import contextlib
import importlib.util
from pathlib import Path
import sys
from urllib.parse import urlsplit

REPO=Path(__file__).resolve().parents[6]


def core_client():
    directory=REPO/'core/fusion-api/rest-api-client/scripts'
    if str(directory) not in sys.path:
        sys.path.insert(0,str(directory))
    name='_event_rest_client_core'
    spec=importlib.util.spec_from_file_location(name,directory/'rest_client_common.py')
    core=importlib.util.module_from_spec(spec)
    sys.modules[name]=core
    spec.loader.exec_module(core)
    return route_diagnostics(core)


def route_diagnostics(core):
    """Apply only to this adapter's private Core module instance."""
    token=core.get_token
    def diagnostic_token(*args,**kwargs):
        with contextlib.redirect_stdout(sys.stderr):
            return token(*args,**kwargs)
    core.get_token=diagnostic_token
    request=core.request_bytes
    def metadata_request(props,url,**options):
        # These UI-advertised services negotiate OpenAPI instead of ADF JSON.
        if options.get('method')=='GET' and urlsplit(url).path in (
                '/fscmRestApi/applcoreApi/v1/attachDocTracker/describe',
                '/fscmRestApi/applcoreApi/v1/attachUpload/describe'):
            options['headers']={**options.get('headers',{}),'Accept':'application/vnd.oracle.openapi3+json'}
        return request(props,url,**options)
    core.request_bytes=metadata_request
    return core


def main():
    return core_client().run_client(description='Events read workflow using Core REST.',
        default_token_cache='auto',scope_property='scope',
        rejected_path_prefix='/api/boss',allow_service_routes=True)


if __name__=='__main__':
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f'Error: {error}',file=sys.stderr)
        raise SystemExit(1)
