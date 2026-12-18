"""Bounded identity/SCIM reads using unchanged core OAuth transport.

No login, refresh, role mutation or token persistence. Existing session only.
Cryptography is optional at import time; missing verification support fails closed.
"""
from __future__ import annotations

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security


import base64
from contextlib import contextmanager
from datetime import datetime, timezone, timedelta
import json
import math
import os
from pathlib import Path
import sys
import subprocess
import time
from urllib.parse import urlencode, urljoin, urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler

REPO = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(REPO / "core/auth/fusion-oauth-authentication/scripts"))
from fusion_auth import (read_properties, load_file_cached_access_token, token_cache_path,
                         authorized_urlopen, authorized_token_authority,
                         oauth_endpoints)
from catalog_access import binding


class CatalogMetadataRedirectGuard(HTTPRedirectHandler):
    """A Catalog identity metadata lookup must not follow any redirect."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class IdentityError(ValueError):
    pass


def require_identity_metadata_url(props, url):
    """Allow read-only OIDC metadata only on the policy-bound token issuer."""
    token_url = urlsplit(props["tokenUrl"])
    candidate = urlsplit(url)
    for parsed in (token_url, candidate):
        if (parsed.scheme != "https" or not parsed.hostname or parsed.username
                or parsed.password or parsed.query or parsed.fragment
                or any(part in (".", "..") for part in parsed.path.split("/"))):
            raise IdentityError("Identity metadata URL is not canonical HTTPS")
    if ((candidate.hostname.casefold(), candidate.port or 443)
            != (token_url.hostname.casefold(), token_url.port or 443)):
        raise IdentityError("Identity metadata URL differs from the trusted issuer")


@contextmanager
def proxy_policy(no_proxy=False):
    names = ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY",
             "http_proxy", "https_proxy", "all_proxy", "no_proxy")
    before = {k: os.environ.get(k) for k in names}
    try:
        if no_proxy:
            for k in names:
                os.environ.pop(k, None)
            os.environ["NO_PROXY"] = os.environ["no_proxy"] = "*"
        yield
    finally:
        if no_proxy:
            for k, v in before.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v


def verified_subject(props, token, fetch, now=None):
    """Verify RS256, issuer, client, audience, lifetime and user mapping."""
    try:
        from cryptography.hazmat.primitives.asymmetric import rsa, padding
        from cryptography.hazmat.primitives import hashes
    except ImportError:
        raise IdentityError('Identity verification support unavailable: cryptography') from None
    try:
        def decode(s):
            return base64.b64decode(s + "=" * (-len(s) % 4), altchars=b"-_", validate=True)
        if len(token) > 65536:
            raise ValueError()
        head, body, signature = token.split(".")
        header = json.loads(decode(head))
        if header.get("alg") != "RS256" or not header.get("kid") or header.get("crit"):
            raise ValueError()
        url = urljoin(props["tokenUrl"], "/.well-known/openid-configuration")
        require_identity_metadata_url(props, url)
        discovery = fetch(url, False)
        issuer = urlsplit(discovery.get("issuer", ""))
        if (issuer.scheme != "https" or not issuer.hostname or issuer.username
                or issuer.password or issuer.query or issuer.fragment):
            raise ValueError()
        require_identity_metadata_url(props, discovery["jwks_uri"])
        keys = fetch(discovery["jwks_uri"], True)["keys"]
        keys = [k for k in keys if k.get("kid") == header["kid"] and k.get("kty") == "RSA"
                and k.get("use", "sig") == "sig" and k.get("alg", "RS256") == "RS256"
                and "verify" in k.get("key_ops", ["verify"])]
        if len(keys) != 1:
            raise ValueError()
        key = keys[0]
        rsa.RSAPublicNumbers(int.from_bytes(decode(key["e"]), "big"),
                             int.from_bytes(decode(key["n"]), "big")).public_key().verify(
            decode(signature), (head + "." + body).encode("ascii"), padding.PKCS1v15(), hashes.SHA256())
        claims = json.loads(decode(body))
        instant = time.time() if now is None else now
        exp = claims.get("exp")
        if type(exp) not in (int, float) or not math.isfinite(exp) or instant >= exp:
            raise ValueError()
        for k in ("nbf", "iat"):
            v = claims.get(k)
            if v is not None and (type(v) not in (int, float) or not math.isfinite(v) or v > instant):
                raise ValueError()
        aud = claims.get("aud", [])
        if isinstance(aud, str):
            aud = [aud]
        if (not discovery.get("issuer") or claims.get("iss") != discovery["issuer"]
                or props.get("issuer", discovery["issuer"]) != claims["iss"]
                or claims.get("client_id") != props["clientId"]
                or props["restBaseUrl"].rstrip("/") not in aud
                or claims.get("sub_type") != "user" or claims.get("sub_mappingattr") != "userName"):
            raise ValueError()
        user = claims.get("sub")
        if not isinstance(user, str) or not user.strip() or any(ord(c) < 32 for c in user):
            raise ValueError()
        return {"userName": user, "source": "verified_oauth_subject"}
    except Exception:
        raise IdentityError("Identity unverified: check session, identity metadata and cryptography support") from None


def exact_user_roles(payload, username):
    if not isinstance(payload, dict):
        raise IdentityError("SCIM response is not an object")
    users = payload.get("Resources")
    if not isinstance(users, list) or len(users) != 1:
        raise IdentityError("SCIM user lookup is missing, ambiguous or incomplete")
    more = payload.get("hasMore")
    total = payload.get("totalResults", 1)
    if (more is not None and more is not False) or type(total) is not int or total != 1:
        raise IdentityError("SCIM pagination is incomplete")
    user = users[0]
    if (not isinstance(user, dict) or not isinstance(user.get("userName"), str)
            or user["userName"].casefold() != username.casefold()
            or not (user.get("active") is True or user.get("active") == "true")
            or not isinstance(user.get("roles"), list)
            or (user.get("rolesHasMore") is not None and user.get("rolesHasMore") is not False)):
        raise IdentityError("SCIM account or complete role collection unavailable")
    roles = []
    for role in user["roles"]:
        if not isinstance(role, dict):
            raise IdentityError("Malformed SCIM role")
        code = role.get("value") or role.get("name")
        if not isinstance(code, str) or not code.strip():
            raise IdentityError("SCIM role code unavailable")
        roles.append(code)
    return {"resource": "/hcmRestApi/scim/Users", "userName": username,
            "active": True, "complete": True, "roles": sorted(set(roles))}


def collect(request, *, no_proxy=False, properties=None, token_cache=None, deadline=None, clock=time.monotonic):
    props = learning_security.checked_properties(read_properties(Path(properties) if properties else REPO / "core/auth/fusionEnv.properties"))
    authorized_token_authority(props)
    session_task = request.get('task') in ('manage-self-paced-learning', 'manage-courses', 'manage-learning-paths', 'manage-events')
    if session_task:
        # Current Core derives endpoints from enrolled trust and owns the
        # external cache path. Never migrate or read the retired repository cache.
        props = {**props, **oauth_endpoints(props)}
    if (props["restBaseUrl"].rstrip("/") != request["host"].rstrip("/")
            or props.get("environment") != request["environment"]):
        raise IdentityError("Configured target differs from requested target")
    token = load_file_cached_access_token(token_cache_path(props, str(token_cache) if token_cache else None), props)
    if not token:
        raise IdentityError("Existing session unavailable; resume through core authentication")
    def read(url, identity=False, authenticated=True):
        remaining = 25 if deadline is None else min(25, deadline - clock())
        if remaining <= 0:
            raise IdentityError('Identity read deadline exhausted')
        headers = {"Accept": "application/json"}
        if authenticated:
            headers["Authorization"] = "Bearer " + token
        try:
            request_url = Request(url, headers=headers, method="GET")
            if identity:
                require_identity_metadata_url(props, url)
                response = build_opener(CatalogMetadataRedirectGuard()).open(request_url, timeout=remaining)
            else:
                response = authorized_urlopen(props, request_url, timeout=remaining)
            with response:
                raw = response.read(1024 * 1024 + 1)
                if len(raw) > 1024 * 1024:
                    raise ValueError()
                if deadline is not None and clock() >= deadline:
                    raise IdentityError("Late identity response")
                return json.loads(raw)
        except Exception:
            raise IdentityError("Read-only identity/role service unavailable; access remains unverified") from None
    with proxy_policy(no_proxy):
        principal = verified_subject(props, token, lambda url, auth: read(url, True, auth))
        if request.get("principal") and request["principal"] != principal["userName"]:
            raise IdentityError("Signed-in principal differs from requested operator")
        request = {**request, "principal": principal["userName"]}
        query = urlencode({"filter": "userName eq " + json.dumps(principal["userName"]), "count": "2"})
        try:
            roles = exact_user_roles(read(props["restBaseUrl"].rstrip("/") + "/hcmRestApi/scim/Users?" + query), principal["userName"])
        except IdentityError:
            roles = {}  # Missing role-read access is not a functional denial.
    if deadline is not None and clock() >= deadline:
        raise IdentityError('Identity read deadline exhausted')
    now = datetime.now(timezone.utc)
    return request, {"binding": binding(request), "checked_at": now.isoformat(),
                     "expires_at": (now + timedelta(minutes=15)).isoformat(),
                     "identity": principal, "scim": roles}


def collect_bounded(request, *, properties, token_cache, deadline, clock=time.monotonic):
    """Bound the entire existing-session identity read, including response bodies.

    Private identity evidence travels only over inherited pipes. The child calls
    the existing owner collector and returns no token. No shell or login route.
    """
    remaining = deadline - clock()
    if not 0 < remaining <= 120:
        raise IdentityError('Identity deadline exhausted or outside the bounded route')
    payload = {'request': request, 'properties': str(properties),
               'token_cache': str(token_cache) if token_cache else None, 'seconds': remaining}
    try:
        completed = subprocess.run([sys.executable, str(Path(__file__).resolve()), '--bounded-identity'],
            input=json.dumps(payload).encode(), capture_output=True, timeout=remaining, check=False)
        if completed.returncode or clock() >= deadline:
            raise IdentityError('Existing identity session unavailable or read deadline exhausted')
        result = json.loads(completed.stdout)
        if not isinstance(result, list) or len(result) != 2 or not all(isinstance(v, dict) for v in result):
            raise IdentityError('Malformed owner identity response')
        return tuple(result)
    except (subprocess.TimeoutExpired, UnicodeError, json.JSONDecodeError):
        raise IdentityError('Identity read timed out or returned invalid evidence') from None


if __name__ == '__main__':
    try:
        if sys.argv[1:] != ['--bounded-identity']:
            raise IdentityError('This internal entry requires a routed bounded identity request')
        payload = json.loads(sys.stdin.buffer.read(1024 * 1024))
        seconds = payload['seconds']
        if type(seconds) not in (int, float) or not 0 < seconds <= 120:
            raise IdentityError('Invalid identity budget')
        result = collect(payload['request'], properties=payload['properties'],
                         token_cache=payload['token_cache'], deadline=time.monotonic() + seconds)
        print(json.dumps(result))
    except Exception:
        print('Bounded existing-session identity read unavailable', file=sys.stderr)
        raise SystemExit(1)
