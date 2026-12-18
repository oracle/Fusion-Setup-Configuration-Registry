"""Typed client for ERP Data Insights workflow rule deployment and WCC byte transfer."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import quote, urlencode, urljoin, urlsplit

from identity_binding import acquire
from rule_zip import MAX_ZIP_BYTES
from runtime_safety import ROOT, import_helper, load_helper, reject_links

ENDPOINT = "/api/erp/erpdatainsightssignal/v1/workflows/ruleDeployments"
OPAQUE_IDS = ("documentId", "attachmentId")
NUMERIC_IDS = ("workflowId", "uploadId", "requestIdentifier")


def positive_id(value):
    if type(value) not in (int, str) or not re.fullmatch(r"[0-9]{1,19}", str(value)):
        raise ValueError("Expected a positive signed 64-bit ID")
    result = int(value)
    if not 0 < result < 2**63:
        raise ValueError("Expected a positive signed 64-bit ID")
    return result


def opaque_id(value):
    if not isinstance(value, str) or not value or len(value) > 512 or any(ord(c) < 32 for c in value):
        raise ValueError("Expected an opaque SRC resource ID")
    return value


def correlation(body):
    """Preserve typed IDs and safe failure statuses without copying raw responses."""
    evidence = {}
    for key in (*NUMERIC_IDS, *OPAQUE_IDS, "bossStatus", "documentStatus"):
        try:
            if key in body:
                evidence[key] = (opaque_id if key in OPAQUE_IDS else positive_id)(body[key])
        except ValueError:
            continue
    return evidence


def strong_etag(value):
    if not isinstance(value, str):
        raise ValueError("SRC completion requires a strong BOSS ETag")
    opaque = value[1:-1] if value.startswith('"') and value.endswith('"') else value
    if (not re.fullmatch(r"[\x21\x23-\x7e\x80-\xff]{1,512}", opaque)
            or opaque == "*" or opaque.startswith("W/")):
        raise ValueError("SRC completion requires a strong BOSS ETag")
    return value


def auth_args():
    return argparse.Namespace(access_token=None, redirect_url=None, auth_code=None,
                              open_browser=True, callback_timeout=300, token_cache="auto",
                              force_login=False)


class PhaseError(RuntimeError):
    def __init__(self, status=None, body=None):
        super().__init__("SRC phase failed; reconcile the saved run before retrying")
        body = body if isinstance(body, dict) else {}
        self.evidence = correlation(body)
        if status is not None:
            self.evidence["httpStatus"] = status
        if body.get("error") in ("BOSS_CALL_FAILED", "INVALID_BOSS_RESPONSE", "INVALID_SRC_REQUEST",
                                 "USER_CONTEXT_REQUIRED", "SRC_REQUEST_TOO_LARGE"):
            self.evidence["error"] = body["error"]
        self.failure_class = ("authorization_or_privilege" if status in (401, 403) else
                              "fusion_api_error" if status is not None else "transport_or_environment")


def json_object(raw):
    try:
        body = json.loads(raw)
    except (ValueError, UnicodeError):
        return None
    return body if isinstance(body, dict) else None


class SrcClient:
    def __init__(self, props, subject=None):
        self.rest = import_helper("rest_client_common",
            ROOT / "core/fusion-api/rest-api-client/scripts/rest_client_common.py")
        self.props = self.rest.props_with_scope_property(props, "erp_scope")
        self.url = self.rest.build_url(self.props, ENDPOINT, {})
        self.subject = subject
        self.token = None

    def call(self, phase, **fields):
        if self.token is None:
            self.token = acquire(self.props, auth_args(), self.subject, provider=self.rest.get_token)
        payload = {"phase": phase, **fields}
        try:
            raw, _, status = self.rest.request_bytes(self.props, self.url, method="POST",
                access_token=self.token, headers={}, json_body=payload, timeout=60)
        except self.rest.FusionHttpError as exc:
            raise PhaseError(exc.status_code, json_object(exc.body)) from None
        except (OSError, RuntimeError, ValueError):
            raise PhaseError() from None
        body = json_object(raw)
        if status != 200 or body is None:
            raise PhaseError(status, body)
        return body


def signed_fields(body, key):
    fields = body.get(key)
    if (not isinstance(fields, dict) or not fields or
            any(not isinstance(k, str) or not k or any(c in k for c in '"\r\n\x00')
                or type(v) not in (str, int) for k, v in fields.items())):
        raise ValueError("Invalid SRC signed transfer parameters")
    return fields


class WccClient:
    def __init__(self, props, subject=None):
        self.ucm = load_helper("src_wcc_transport",
            ROOT / "core/fusion-api/ucm-rest-client/scripts/ucm_rest_client.py")
        self.props = props
        self.subject = subject
        self.base = props["restBaseUrl"].rstrip("/") + "/documents"
        self.authorization = None

    def request(self, method, url, *, body=None, headers=None):
        self.ucm.require_authorized_rest_url(self.props, url)
        if self.authorization is None:
            token = acquire(self.props, auth_args(), self.subject, provider=self.ucm.get_token)
            self.authorization = self.ucm.BoundAccessToken("Bearer " + token,
                self.ucm.request_context(self.props, token))
        try:
            raw, _, status = self.ucm.request_bytes(self.props, url, method=method,
                authorization=self.authorization, body=body, headers=headers, timeout=60)
        except self.ucm.FusionHttpError as exc:
            raise PhaseError(exc.status_code) from None
        except (OSError, RuntimeError, ValueError):
            raise PhaseError() from None
        return raw, status

    def upload(self, path, expected_hash, prepared):
        file_name = prepared.get("fileName")
        title = prepared.get("title")
        if (not isinstance(file_name, str) or not file_name or file_name in {".", ".."}
                or any(c in file_name for c in '"\\/\r\n\x00')
                or not isinstance(title, str) or not title or any(c in title for c in "\r\n\x00")):
            raise ValueError("Invalid WCC filename or title")
        url = self.base + "/files/data"
        endpoint = prepared.get("contentEndpoint")
        if endpoint is not None:
            if not isinstance(endpoint, str) or not endpoint:
                raise ValueError("SRC returned an unexpected WCC content endpoint")
            bound_endpoint = urljoin(self.props["restBaseUrl"].rstrip("/") + "/", endpoint)
            self.ucm.require_authorized_rest_url(self.props, bound_endpoint)
            location = urlsplit(bound_endpoint)
            if location.path not in {"/documents/files/data", "/documents"} or location.query or location.fragment:
                raise ValueError("SRC returned an unexpected WCC content endpoint")
        fields = {"dSecurityGroup": "Attachments", "dDocTitle": title,
                  "dDocAccount": "", "dDocType": "Document"}
        signed = signed_fields(prepared, "uploadParameters")
        if fields.keys() & signed.keys() or "primaryFile" in signed:
            raise ValueError("Signed WCC fields collide with reserved multipart fields")
        with reject_links(path).open("rb") as source:
            content = source.read(MAX_ZIP_BYTES + 1)
        if len(content) > MAX_ZIP_BYTES or hashlib.sha256(content).hexdigest() != expected_hash:
            raise ValueError("WCC transfer bytes differ from the approved ZIP")
        body, content_type = self.ucm.encode_multipart(
            {**fields, **signed}, "primaryFile", Path(path), file_name=file_name,
            content_type="application/zip", file_content=content)
        raw, status = self.request("POST", url, body=body, headers={"Content-Type": content_type})
        response = json_object(raw)
        if status != 201 or not response or str(response.get("errorCode")) != "0":
            raise PhaseError(status)
        name = opaque_id(response.get("dDocName"))
        if name in {".", ".."} or any(c in name for c in "/\\"):
            raise ValueError("Invalid WCC content name")
        return name, str(positive_id(response.get("dID")))

    def verify(self, name, expected_hash, completed):
        params = signed_fields(completed, "downloadParameters")
        url = self.base + "/files/" + quote(name, safe="") + "/data?" + urlencode(params)
        raw, status = self.request("GET", url)
        if status != 200 or len(raw) > MAX_ZIP_BYTES or hashlib.sha256(raw).hexdigest() != expected_hash:
            raise ValueError("WCC download did not match the approved ZIP")
