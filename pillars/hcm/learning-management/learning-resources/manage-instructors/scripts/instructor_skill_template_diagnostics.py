"""Bounded Oracle validation errors, without retaining raw bodies or headers."""
import json
import re
import urllib.error

LIMIT = 65536


def safe_text(value, secrets):
    if not isinstance(value, str):
        return None
    for secret in secrets:
        if isinstance(secret, str) and secret:
            value = value.replace(secret, '<redacted>')
    value = re.sub(r'(?i)\bBearer\s+[^\s,;"<>]+', 'Bearer <redacted>', value)
    value = re.sub(r'eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+', '<redacted>', value)
    value = re.sub(r'(?i)\b(access_token|refresh_token|id_token|client_secret|password|authorization)'
                   r'\s*[=:]\s*(?:"[^"]*"|\S+)', r'\1=<redacted>', value)
    value = re.sub(r'(?i)([?&]code=)[^&\s]+', r'\1<redacted>', value)
    return ''.join(c if ord(c) >= 32 else ' ' for c in value)[:2000]


def parse_body(raw, secrets=(), content_type=''):
    if not isinstance(raw, bytes) or len(raw) > LIMIT:
        return []
    text = raw.decode('utf-8', errors='replace')
    try:
        body = json.loads(text)
    except ValueError:
        # ADF also returns plain JBO validation text. Never retain HTML/error
        # pages or arbitrary non-Oracle text as a business diagnostic.
        plain = content_type.lower().split(';', 1)[0].strip() == 'text/plain' and len(raw) <= 4096
        oracle = re.match(r'\s*(?:JBO|FND|WLF|ORA)-[0-9]+:', text)
        html = re.match(r'\s*<(?:!doctype|html|head|body)', text, flags=re.I)
        return [{'message': safe_text(text, secrets)}] if (plain or oracle) and not html else []
    if not isinstance(body, dict):
        return []
    rows = [body]
    details = body.get('o:errorDetails', body.get('errorDetails', []))
    if isinstance(details, list):
        rows += [row for row in details[:8] if isinstance(row, dict)]
    errors = []
    for row in rows:
        result = {}
        for key, sources in [('code', ('o:errorCode', 'errorCode')),
                             ('message', ('message', 'detail', 'title')),
                             ('field', ('o:errorPath', 'errorPath'))]:
            value = next((row[name] for name in sources if isinstance(row.get(name), str)), None)
            if value:
                result[key] = safe_text(value, secrets)
        if result and result not in errors:
            errors.append(result)
    return errors


def capture(error, secrets=()):
    cause = error.__cause__
    if not isinstance(cause, urllib.error.HTTPError):
        return None
    try:
        errors = parse_body(cause.read(LIMIT + 1), secrets, str((cause.headers or {}).get('Content-Type', '')))
    except Exception:
        errors = []
    finally:
        cause.close()
    return {'oracleErrors': errors} if errors else None
