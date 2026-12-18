"""Benefits-owned compatibility adapter over the shared core REST client."""
import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import sys
import time
from typing import Any, Callable
import urllib.error
import urllib.request

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
REPOSITORY_ROOT = SKILL_ROOT.parents[4]

# ---- shared core REST client ----
REST_CLIENT_SCRIPTS = REPOSITORY_ROOT / "core" / "fusion-api" / "rest-api-client" / "scripts"
if str(REST_CLIENT_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(REST_CLIENT_SCRIPTS))

import rest_client_common as rest_client_compat  # noqa: E402


# Keep this task runnable against the REST client currently present on each
# supported branch. Newer branches provide these transport conveniences in
# core; older branches receive the same interface here without changing core.
if not hasattr(rest_client_compat, "RestResponse"):
    @dataclass(frozen=True)
    class _RestResponse:
        status: int
        headers: dict[str, str]
        body: Any


    @dataclass(frozen=True)
    class _PollOutcome:
        value: Any
        state: str
        elapsed_seconds: int


    def _poll_until(
        fetch: Callable[[], Any],
        classify: Callable[[Any], str],
        *,
        wait_seconds: int,
        poll_interval: int,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], None] = time.sleep,
        on_observation: Callable[[Any, int], None] | None = None,
    ) -> _PollOutcome:
        started = clock()
        while True:
            value = fetch()
            elapsed = max(0, int(clock() - started))
            if on_observation is not None:
                on_observation(value, elapsed)
            state = classify(value)
            if state not in {"continue", "success", "failure"}:
                raise ValueError(f"Unsupported poll classification: {state}")
            if state != "continue":
                return _PollOutcome(value=value, state=state, elapsed_seconds=elapsed)
            if elapsed >= wait_seconds:
                return _PollOutcome(value=value, state="timeout", elapsed_seconds=elapsed)
            sleep(poll_interval)


    class _FusionRestSession:
        def __init__(
            self,
            props: dict[str, str],
            args: argparse.Namespace,
            *,
            default_headers: dict[str, str] | None = None,
        ) -> None:
            self.props = props
            self.args = args
            self.default_headers = dict(default_headers or {})
            self.access_token = rest_client_compat.get_token(props, args)

        def request(
            self,
            method: str,
            path: str,
            *,
            json_body: dict[str, Any] | None = None,
            raw_body: bytes | None = None,
            content_type: str | None = None,
            expected: set[int],
            retry_auth: bool = True,
            parse_json: bool = True,
            accept: str = "application/json",
        ) -> _RestResponse:
            if json_body is not None and raw_body is not None:
                raise ValueError("Provide JSON or raw request content, not both.")
            url = rest_client_compat.build_url(self.props, path, {})
            headers = dict(self.default_headers)
            headers["Accept"] = accept
            headers["Authorization"] = f"Bearer {self.access_token}"
            body = raw_body
            if json_body is not None:
                body = json.dumps(json_body).encode("utf-8")
            if content_type:
                headers["Content-Type"] = content_type
            request = urllib.request.Request(url, data=body, headers=headers, method=method)
            try:
                response_context = rest_client_compat.authorized_urlopen(
                    self.props, request, timeout=getattr(self.args, "timeout", 60),
                    access_token=self.access_token,
                )
                with response_context as response:
                    contents = response.read()
                    response_headers = dict(response.headers.items())
                    status = response.status
            except urllib.error.HTTPError as exc:
                contents = exc.read()
                if (
                    retry_auth
                    and method == "GET"
                    and exc.code in {401, 403}
                    and not getattr(self.args, "access_token", None)
                ):
                    self.access_token = rest_client_compat.get_token(
                        self.props, self.args, force_login=True
                    )
                    return self.request(
                        method,
                        path,
                        json_body=json_body,
                        raw_body=raw_body,
                        content_type=content_type,
                        expected=expected,
                        retry_auth=False,
                        parse_json=parse_json,
                        accept=accept,
                    )
                raise rest_client_compat.FusionHttpError(
                    exc.code, url, contents.decode("utf-8", errors="replace")
                ) from exc
            except urllib.error.URLError as exc:
                raise RuntimeError(f"Failed calling {url}: {exc.reason}") from exc

            if status not in expected:
                raise rest_client_compat.FusionHttpError(
                    status, url, f"Unexpected HTTP status {status}"
                )
            if not parse_json:
                parsed_body: Any = contents
            elif not contents.strip():
                parsed_body = {}
            else:
                try:
                    parsed_body = json.loads(contents.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    raise RuntimeError(
                        f"Fusion returned a non-JSON response from {url}"
                    ) from exc
            return _RestResponse(status=status, headers=response_headers, body=parsed_body)


    rest_client_compat.RestResponse = _RestResponse
    rest_client_compat.PollOutcome = _PollOutcome
    rest_client_compat.poll_until = _poll_until
    rest_client_compat.FusionRestSession = _FusionRestSession
