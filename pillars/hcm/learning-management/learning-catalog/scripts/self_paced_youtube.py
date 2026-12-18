"""Conditional single-video embedding proposals; no network or playback claims."""
from copy import deepcopy
import re
from urllib.parse import parse_qs, urlencode, urlsplit

import self_paced_content_contract as content


def embed_url(url):
    parsed = urlsplit(url)
    if (parsed.scheme not in ('http', 'https') or parsed.username or parsed.password
            or parsed.port is not None or parsed.fragment):
        raise ValueError('SPL-YOUTUBE: an ordinary single-video URL without credentials, port or fragment is required')
    query = parse_qs(parsed.query, keep_blank_values=True)
    if any(len(v) != 1 or not v[0] for v in query.values()):
        raise ValueError('SPL-YOUTUBE: duplicate or empty parameters are unsupported')
    host = parsed.hostname
    if host in ('youtube.com', 'www.youtube.com', 'm.youtube.com') and parsed.path == '/watch':
        video = query.pop('v', [None])[0]
    elif host in ('youtube.com', 'www.youtube.com') and parsed.path.startswith('/embed/'):
        video = parsed.path.removeprefix('/embed/')
    elif host == 'youtu.be':
        video = parsed.path.removeprefix('/')
    else:
        raise ValueError('SPL-YOUTUBE: supported forms are watch?v=, youtu.be/ and /embed/ single-video URLs')
    if not isinstance(video, str) or not re.fullmatch(r'[A-Za-z0-9_-]{11}', video):
        raise ValueError('SPL-YOUTUBE: a single 11-character video ID is required')
    for tracking in ('si', 'feature'):
        query.pop(tracking, None)
    if set(query) - {'t', 'start', 'end'} or 't' in query and 'start' in query:
        raise ValueError('SPL-YOUTUBE: unsupported playback parameters; clarify rather than silently discard them')
    if 't' in query:
        query['start'] = query.pop('t')
    if any(not re.fullmatch(r'[0-9]+', v[0]) for v in query.values()):
        raise ValueError('SPL-YOUTUBE: playback offsets must be seconds')
    if 'end' in query and int(query['end'][0]) <= int(query.get('start', ['0'])[0]):
        raise ValueError('SPL-YOUTUBE: end must follow start')
    suffix = urlencode({k: v[0] for k, v in sorted(query.items())})
    return 'https://www.youtube.com/embed/' + video + ('?' + suffix if suffix else '')


def proposal(request):
    """Prepare a candidate for fresh capability reads, never modify web-link intent."""
    original = content.intent(request)
    normalized = embed_url(original['url'])
    result = deepcopy(request)
    inputs = result['inputs']
    sources = [inputs, *inputs.get('content', [])]
    for source in sources:
        for key in ('sourceLaunchURL', 'content_url'):
            if key in source:
                source[key] = normalized
        if 'displayMode' in source:
            source['displayMode'] = 'ORA_WLF_EMBED'
    inputs['displayMode'] = 'ORA_WLF_EMBED'
    return {'request': result, 'original_url': original['url'], 'normalized_url': normalized,
            'limitation': 'Embedding still depends on video-owner permissions and Fusion learner playback verification.'}


def available(candidate, fact, now=None):
    """Offer only a fully qualified, request-bound candidate; never fabricate facts."""
    try:
        requested = content.intent(candidate)
        return (requested['options'].get('displayMode') == 'ORA_WLF_EMBED'
                and embed_url(requested['url']) == requested['url']
                and content.assess(candidate, fact, now)['status'] == 'satisfied')
    except (KeyError, TypeError, ValueError):
        return False
