"""Validate retained language ownership for export-backed code text updates.

No locale is guessed and no translation identity is created or changed.
"""
import datetime as dt
import hashlib
import re
from pathlib import Path

TEXT = ('Meaning', 'Description')


def source_language(old, translations, snapshot, environment, now):
    profile = snapshot.get('translation_verification', {})
    try:
        age = (now - dt.datetime.fromisoformat(profile['captured_at'].replace('Z', '+00:00'))).total_seconds()
        languages = profile['installed_languages']
        refs = profile['source_refs']
        policy = Path(__file__).resolve().parents[1] / 'references/generated-translations.json'
        valid = (profile.get('schema_version') == 'mcc-generated-translations-v1'
                 and profile.get('complete') is True and profile.get('environment') == environment
                 and 0 <= age <= 3600 and isinstance(languages, list) and languages
                 and all(isinstance(v, str) and re.fullmatch(r'[A-Za-z0-9_]{1,4}', v) for v in languages)
                 and len(languages) == len(set(languages))
                 and profile.get('policy_sha256') == hashlib.sha256(policy.read_bytes()).hexdigest()
                 and isinstance(refs, list) and refs
                 and all(isinstance(r, dict) and r.get('method') == 'GET'
                         and r.get('endpoint') == '/api/boss/data/objects/ora/commonAppsInfra/objects/v1/languages/$views/installedLanguage'
                         and r.get('path') and re.fullmatch(r'[0-9a-f]{64}', r.get('sha256', '')) for r in refs))
    except (KeyError, TypeError, ValueError):
        valid = False
    if not valid:
        raise ValueError('Text update requires fresh complete environment-bound installed-language evidence.')
    by_language = {}
    for row in translations:
        language = row.get('Language')
        source = row.get('SourceLang')
        if (not isinstance(language, str) or language not in languages or language in by_language
                or not isinstance(source, str) or source not in languages):
            raise ValueError('Text update translation identities are missing, duplicated or uninstalled.')
        for field in ('LookupType', 'LookupCode', 'ViewApplicationId'):
            if str(row.get(field, '')) != str(old[field]):
                raise ValueError('Text update translation identity differs from its retained parent.')
        if any(field not in row for field in TEXT):
            raise ValueError('Text update needs both retained label fields for every language.')
        by_language[language] = row
    if set(by_language) != set(languages):
        raise ValueError('Text update requires the complete installed translation population.')
    for row in translations:
        source = by_language.get(row['SourceLang'])
        if source is None or source['SourceLang'] != source['Language']:
            raise ValueError('Text update has an unresolved or cyclic source-language relationship.')
        if any(row[field] != source[field] for field in TEXT):
            raise ValueError('Inherited translation text differs from its retained source.')
    roots = [row['Language'] for row in translations
             if row['Language'] == row['SourceLang']
             and all(row[field] == old[field] for field in TEXT)]
    if len(roots) != 1:
        raise ValueError('Text update projection has no unique observed source-language group.')
    return roots[0]
