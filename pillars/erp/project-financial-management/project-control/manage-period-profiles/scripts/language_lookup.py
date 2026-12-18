"""Resolve one source language from target evidence under explicit FSCR policy."""
from datetime import datetime, timezone
import hashlib
import json

from calendar_lookup import origin

ENDPOINT = '/fscmRestApi/resources/11.13.18.05/languagesLOV'
ACQUIRED_BY = 'core.fusion-api.rest-api-client'
OMITTED = object()


class LanguageLookupError(ValueError):
    pass


def require(condition, code):
    if not condition:
        raise LanguageLookupError(code)


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     allow_nan=False, separators=(',', ':')).encode()).hexdigest()


def checked_rows(evidence, environment=None, *, now=None):
    require(isinstance(evidence, dict), 'LANGUAGE_LOOKUP_UNAVAILABLE')
    require(evidence.get('endpoint') == ENDPOINT and evidence.get('complete') is True
            and evidence.get('acquiredBy') == ACQUIRED_BY, 'LANGUAGE_LOOKUP_INCOMPLETE')
    try:
        target = origin(evidence.get('environment', ''))
        require(environment is None or target == origin(environment), 'LANGUAGE_LOOKUP_TARGET_MISMATCH')
    except (TypeError, ValueError) as exc:
        if isinstance(exc, LanguageLookupError):
            raise
        raise LanguageLookupError('LANGUAGE_LOOKUP_TARGET_INVALID') from None
    now = now or datetime.now(timezone.utc)
    require(isinstance(now, datetime) and now.tzinfo is not None, 'LANGUAGE_LOOKUP_TIME_INVALID')
    try:
        captured = datetime.fromisoformat(evidence['capturedAt'])
        age = (now - captured).total_seconds()
    except (KeyError, ValueError, TypeError):
        raise LanguageLookupError('LANGUAGE_LOOKUP_TIME_INVALID') from None
    max_age = evidence.get('maxAgeSeconds')
    require(type(max_age) is int and 0 < max_age <= 1800 and 0 <= age <= max_age,
            'LANGUAGE_LOOKUP_EXPIRED')
    rows = evidence.get('items')
    require(isinstance(rows, list), 'LANGUAGE_LOOKUP_INCOMPLETE')
    seen = set()
    for row in rows:
        require(isinstance(row, dict)
                and isinstance(row.get('LanguageCode'), str)
                and 0 < len(row['LanguageCode']) <= 4
                and row['LanguageCode'].isascii() and row['LanguageCode'].isalnum()
                and isinstance(row.get('Description'), str) and bool(row['Description'].strip())
                and isinstance(row.get('InstalledFlag'), str) and len(row['InstalledFlag']) == 1
                and isinstance(row.get('ActivationStatus'), str), 'LANGUAGE_LOOKUP_INCOMPLETE')
        key = row['LanguageCode'].casefold()
        require(key not in seen, 'LANGUAGE_LOOKUP_AMBIGUOUS')
        seen.add(key)
    return rows


def resolve(choice=OMITTED, evidence=None, *, environment=None, now=None):
    """Explicit choice or one target base row. No text/row-frequency inference.

    Legacy explicit native codes may still use the separately checked task-export
    pair when no catalog is supplied. Human labels and all defaults require it.
    """
    explicit = choice is not OMITTED
    if explicit:
        require(isinstance(choice, str) and bool(choice.strip()), 'SOURCE_LANGUAGE_CHOICE_INVALID')
    if evidence is None and explicit:
        require(0 < len(choice) <= 4 and choice.isascii() and choice.isalnum(),
                'LANGUAGE_LOOKUP_UNAVAILABLE')
        return dict(code=choice, label=None, source='explicit', policy='explicit_export_code',
                    requestedChoice=choice, catalogValidation='not_checked')
    rows = checked_rows(evidence, environment, now=now)
    if explicit:
        selected = choice
        key = selected.strip().casefold()
        matches = [r for r in rows if key in
                   {r['LanguageCode'].casefold(), r['Description'].strip().casefold()}]
        require(bool(matches), 'SOURCE_LANGUAGE_NOT_FOUND')
        require(len(matches) == 1, 'SOURCE_LANGUAGE_AMBIGUOUS')
        source = 'explicit'
    else:
        selected = None
        matches = [r for r in rows if r['InstalledFlag'] == 'B']
        require(bool(matches), 'SOURCE_LANGUAGE_CHOICE_REQUIRED')
        require(len(matches) == 1, 'SOURCE_LANGUAGE_AMBIGUOUS')
        source = 'target_base_language'
    row = matches[0]
    require(row['InstalledFlag'] in {'B', 'I'}, 'SOURCE_LANGUAGE_NOT_INSTALLED')
    return dict(code=row['LanguageCode'], label=row['Description'], source=source,
                policy='explicit_choice' if explicit else 'fscr_' + source,
                requestedChoice=selected, catalogValidation='checked',
                catalogSha256=fingerprint(evidence))
