"""Declared currenciesLOV GET only, existing managed cache, no login or retry."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys
from currency_receipt import digest, origin
from environment_identity import same_environment
from currency_reference import request_plan

class CurrencyTransportError(ValueError):
    def __init__(self, failure_class, message):
        self.failure_class=failure_class
        super().__init__(message)

def load_core_provider(repo, relative):
    """Load one exact repository file after checking its origin."""
    root = Path(repo).resolve(strict=True)
    path = root / relative
    if not path.is_relative_to(root) or not path.is_file() or path.resolve(strict=True) != path:
        raise ValueError('Policy Core provider must be a regular file in the selected repository')
    name = path.stem
    existing = sys.modules.get(name)
    if existing is not None:
        if getattr(existing, '__file__', None) is None or Path(existing.__file__).resolve() != path:
            raise ValueError('Loaded Policy Core provider differs from the selected repository')
        return existing
    spec = spec_from_file_location(name, path)
    if spec is None or spec.loader is None or spec.origin != str(path):
        raise ValueError('Cannot resolve the selected Policy Core provider')
    module = module_from_spec(spec)
    previous_path = sys.path[:]
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    finally:
        sys.path[:] = previous_path
    return module


def core_get(repo, properties, binding):
    repo,properties=Path(repo),Path(properties)
    auth=load_core_provider(repo, 'core/auth/fusion-oauth-authentication/scripts/fusion_auth.py')
    common=load_core_provider(repo, 'core/fusion-api/rest-api-client/scripts/rest_client_common.py')
    auth_path,common_path=Path(auth.__file__),Path(common.__file__)
    watched=[properties,auth_path,common_path,Path(__file__),Path(__file__).with_name('currency_reference.py')]
    hashes={p:digest(p) for p in watched}
    def unchanged():
        if any(digest(p)!=sha for p,sha in hashes.items()):
            raise ValueError('Currency profile or transport changed')
    try:
        props=auth.read_properties(properties)
        if not same_environment(props.get('environment'), binding['environment']) or origin(props.get('restBaseUrl'))!=origin(binding['origin']):
            raise CurrencyTransportError('input_validation','Currency profile differs from explicit target')
        unchanged()
        auth.authorized_token_authority(props)
        scoped=common.props_with_scope_property(props,'scope')
        token=auth.load_cached_access_token(scoped,auth.token_cache_path(scoped,'auto'))
        if not token:raise ValueError('cache unavailable')
        bound=auth.BoundAccessToken(token,auth.request_context(scoped));token=None
    except CurrencyTransportError:raise
    except Exception:
        raise CurrencyTransportError('auth_authz','Existing authorized currency token cache unavailable; authenticate through the separate workflow') from None
    def get(request,response):
        unchanged();response=Path(response)
        if response.exists() or response.is_symlink():raise ValueError('Currency response destination must be new')
        expected=request_plan(request.get('currency_code'),binding['as_of'],request.get('query',{}).get('offset'))
        if request!=expected:raise ValueError('Only the exact declared currency GET request is permitted')
        url=common.build_url(scoped,origin(binding['origin'])+request['path'],request['query'])
        try:
            content,headers,status=common.request_bytes(scoped,url,method='GET',access_token=bound,
                headers=request['headers'],json_body=None,timeout=20)
        except auth.FusionHttpError as error:
            raise CurrencyTransportError('auth_authz' if error.status_code in {401,403} else 'fusion_api',
                'Currency GET failed with HTTP '+str(error.status_code)+'; no login or retry attempted') from None
        except Exception:
            raise CurrencyTransportError('transport_environment','Currency GET transport failed; no retry attempted') from None
        unchanged()
        if status!=200:raise CurrencyTransportError('auth_authz' if status in {401,403} else 'fusion_api','Currency GET did not return HTTP200; no retry attempted')
        with response.open('xb') as stream:stream.write(content)
        return status
    return get
