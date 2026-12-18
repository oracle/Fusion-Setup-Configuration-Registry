"""Verified OAuth user identity for the Learning Resources consumer."""
from __future__ import annotations
import base64
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "core/auth/fusion-oauth-authentication/scripts"))
from learning_resources_transport import require_authorized_identity_url as require_authorized_token_url, build_service_opener, oauth_endpoints


class IdentityMetadataRedirectGuard(urllib.request.HTTPRedirectHandler):
    """Identity discovery/JWKS reads never follow a redirect with credentials."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

class PrincipalResolutionError(RuntimeError):
    """Safe, actionable authenticated-identity failure."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def resolve_authenticated_principal(props, access_token, *, expected_username=None,
                                    timeout=30, fetch_json=None, now=None):
    """Verify the current user token before using its subject for SCIM lookup.

    Discovery and JWKS are fetched only from the configured identity authority.
    Tokens and raw claims are never returned or persisted by this helper.
    """
    try:
        from cryptography.hazmat.primitives.asymmetric import rsa, padding
        from cryptography.hazmat.primitives import hashes
    except ImportError as exc:
        raise PrincipalResolutionError("identity_dependency_missing",
            "Install the Learning Resources requirements (cryptography) and retry") from exc

    def decode(value):
        return base64.b64decode(value + "=" * (-len(value) % 4), altchars=b"-_", validate=True)

    def fetch(url, authenticated=False):
        require_authorized_token_url(props, url)
        if fetch_json is not None:
            return fetch_json(url, authenticated=authenticated)
        headers = {"Accept": "application/json"}
        if authenticated:
            headers["Authorization"] = "Bearer " + access_token
        request = urllib.request.Request(url, headers=headers)
        # Never follow a metadata redirect with the bearer token.
        opener = build_service_opener(url, IdentityMetadataRedirectGuard(),
                                      internal_environment_url=urllib.parse.urlunsplit(
                                          (*urllib.parse.urlsplit(url)[:2], '', '', '')))
        try:
            with opener.open(request, timeout=timeout) as response:
                raw = response.read(1024 * 1024 + 1)
                if len(raw) > 1024 * 1024:
                    raise ValueError("oversized identity metadata")
                return json.loads(raw)
        except Exception as exc:
            status = getattr(exc, "code", None)
            suffix = f" (HTTP {status})" if isinstance(status, int) else ""
            raise PrincipalResolutionError("identity_metadata_unavailable",
                "Cannot read identity discovery/signing keys" + suffix +
                "; check authentication and identity-server connectivity") from exc

    try:
        parts = access_token.split(".")
        if len(parts) != 3 or len(access_token) > 65536:
            raise ValueError("invalid token")
        header = json.loads(decode(parts[0]))
        if header.get("alg") != "RS256" or not header.get("kid") or header.get("crit"):
            raise ValueError("unsupported signing header")
        discovery = fetch(urllib.parse.urljoin(oauth_endpoints(props)["tokenUrl"], "/.well-known/openid-configuration"))
        jwks = fetch(discovery["jwks_uri"], authenticated=True)
        keys = [k for k in jwks["keys"] if k.get("kid") == header["kid"]
                and k.get("kty") == "RSA" and k.get("use", "sig") == "sig"
                and k.get("alg", "RS256") == "RS256"
                and "verify" in k.get("key_ops", ["verify"])]
        if len(keys) != 1:
            raise ValueError("signing key not unique")
        key = keys[0]
        public_key = rsa.RSAPublicNumbers(int.from_bytes(decode(key["e"]), "big"),
                                         int.from_bytes(decode(key["n"]), "big")).public_key()
        public_key.verify(decode(parts[2]), (parts[0] + "." + parts[1]).encode("ascii"),
                          padding.PKCS1v15(), hashes.SHA256())
        claims = json.loads(decode(parts[1]))
        instant = time.time() if now is None else now
        expiry = claims.get("exp")
        if type(expiry) not in (int, float) or not instant < expiry:
            raise PrincipalResolutionError("login_required", "Sign in to Fusion again; the session has expired")
        for field in ("nbf", "iat"):
            value = claims.get(field)
            if value is not None and (type(value) not in (int, float) or value > instant):
                raise ValueError("token not yet valid")
        audience = claims.get("aud", [])
        audience = [audience] if isinstance(audience, str) else audience
        if (not discovery.get("issuer") or claims.get("iss") != discovery["issuer"]
                or (props.get("issuer") and claims["iss"] != props["issuer"])
                or claims.get("client_id") != props["clientId"]
                or props["restBaseUrl"].rstrip("/") not in audience):
            raise ValueError("token context mismatch")
        if claims.get("sub_type") != "user" or claims.get("sub_mappingattr") != "userName":
            raise PrincipalResolutionError("user_login_required",
                "Sign in with a Fusion user account; this token does not identify a userName")
        username = claims.get("sub")
        if not isinstance(username, str) or not username.strip() or any(ord(c) < 32 for c in username):
            raise ValueError("missing user subject")
        if expected_username is not None and username.casefold() != expected_username.strip().casefold():
            raise PrincipalResolutionError("principal_mismatch",
                "The optional username assertion differs from the signed-in account; sign in with the intended account")
        return {"userName": username, "source": "verified_oauth_subject"}
    except PrincipalResolutionError:
        raise
    except Exception as exc:
        raise PrincipalResolutionError("principal_unverified",
            "Cannot verify the login identity; sign in again or correct the identity configuration") from exc
