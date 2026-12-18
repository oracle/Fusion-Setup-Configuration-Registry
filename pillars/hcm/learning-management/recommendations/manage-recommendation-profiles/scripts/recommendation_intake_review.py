#!/usr/bin/env python3
"""Review one assistant-normalized business request locally; no live authority.

The assistant interprets prose and supplies explicit, sourced suggestions. This
module does not parse prose, verify tenant defaults, or approve a Fusion action.
"""
import argparse
import copy
import json

import recommendation_intake as I
import recommendation_text_intake as Text

SUGGESTIBLE = {'name', 'type', 'category', 'selections', 'audiences'}
QUESTIONS = {
    'name': 'What profile name should be used, or would you like a suggested name?',
    'type': 'Do you want selected resources, automatic resources, or automatic objectives?',
    'audiences': 'Who should receive these recommendations? Supply an existing person or audience reference.',
    'selections': 'Which existing resources or recommendation objective should this profile use?',
    'recommendAs': 'Which recommendation attribution should be used? No applicable tenant default is verified.',
    'processingRule': 'Should processing be One time or Recurring? No universal default is assumed.',
    'category': 'Which supported recommendation category should be used?',
}


MATCHING_QUESTIONS = {
    'uncuratedRoleSkills': 'Include uncurated role skills?',
    'uncuratedResourceSkills': 'Include resources tagged with uncurated skills?',
    'curatedOutcomes': 'Require curated learning outcomes that update the talent profile?',
    'requiredRoleSkills': 'Consider only required role skills and qualifications?',
    'searchResourceCatalog': 'Search the resource catalog for additional matches?',
    'skillSynonyms': 'Include resources profiled with skill synonyms?',
}


def _matching_review(unit):
    """Present freshly assessed controls; default candidates are not live findings."""
    if unit['errors']:
        return []
    return [
        {'key': key, 'input': effect['input'],
         'appliesTo': list(effect['appliesTo']),
         'defaultResolutionRequired': effect['defaultResolutionRequired'],
         'question': MATCHING_QUESTIONS[key] if effect['defaultResolutionRequired'] else None}
        for key, effect in sorted(unit['matching'].items())
    ]


def review(data):
    I.require(isinstance(data, dict) and set(data) - {'textSource'} == {
        'intent', 'target', 'version', 'request', 'suggestions'}, 'Unexpected review fields')
    I.require(I.nonblank(data['intent']), 'Original business intent is required')
    I.require(type(data['version']) is int and data['version'] > 0, 'Positive review version required')
    target = data['target']
    I.require(isinstance(target, dict) and set(target) == {'environment', 'principal'}
              and all(I.nonblank(v) for v in target.values()), 'Explicit target and principal required')
    request = copy.deepcopy(data['request'])
    # Assess first so a malformed source cannot be repaired silently by suggestions.
    I.assess(request)
    I.require(len(request['profiles']) == 1 and isinstance(request['profiles'][0], dict),
              'Conversational review requires exactly one profile; use bulk intake for batches')
    profile = request['profiles'][0]
    text_interpretation = None
    if 'textSource' in data:
        source = data['textSource']
        I.require(isinstance(source, dict) and set(source) == {'format', 'value'}, 'Malformed text source')
        text_interpretation = Text.interpret(source['value'], input_format=source['format'])
        I.require(text_interpretation['status'] == 'local_text_ready',
                  'Resolve source interpretation before normalized review')
        I.require(all(profile.get(key) == value for key, value in text_interpretation['fields'].items()),
                  'Normalized fields differ from source interpretation')
    I.require(profile.get('include') == 'Yes' and I.nonblank(profile.get('profileKey')),
              'Explicit selected local profile key required')
    suggestions = data['suggestions']
    I.require(isinstance(suggestions, dict) and set(suggestions) <= SUGGESTIBLE,
              'Unsupported suggested field')
    disclosed = []
    for field, suggestion in suggestions.items():
        I.require(isinstance(suggestion, dict) and set(suggestion) == {'value', 'basis'}
                  and I.nonblank(suggestion['basis']), 'Suggestion needs a value and explanation')
        # Explicit null/false/zero are errors, not permission to replace input.
        absent = field not in profile or I.blank(profile[field]) or (field in {'audiences', 'selections'} and profile[field] == [])
        I.require(absent, 'Suggestions cannot overwrite explicit input; revise the request')
        defaults = request.get('defaults', {}).get(profile['profileKey'], {})
        I.require(isinstance(defaults, dict) and field not in defaults,
                  'Do not replace a supplied default with a suggestion')
        profile[field] = copy.deepcopy(suggestion['value'])
        disclosed.append({'field': field, 'category': 'C2', **copy.deepcopy(suggestion)})
    assessment = I.assess(request)
    unit = assessment['units'][0]
    questions, seen = [], set()
    # Ask the minimum business intent first, retaining all other field findings.
    missing_intent = [f for f in ('type', 'audiences') if f not in profile or I.blank(profile[f]) or profile[f] == []]
    for finding in unit['errors']:
        field = finding['field']
        if field in seen or (missing_intent and field not in missing_intent):
            continue
        seen.add(field)
        questions.append({'field': field, 'category': 'C1',
                          'question': QUESTIONS.get(field, 'Correct ' + field + ': ' + finding['message'])})
    return {
        **({'textInterpretation': text_interpretation} if text_interpretation is not None else {}),
        'status': 'needs_input' if unit['errors'] else 'needs_suggestion_review' if disclosed else 'local_review_ready',
        'version': data['version'], 'reviewFingerprint': I.digest(data),
        'liveReady': False, 'executionEnabled': False,
        'questions': questions, 'suggestions': disclosed,
        'matchingReview': _matching_review(unit),
        'defaults': copy.deepcopy(unit['defaultsApplied']),
        'omittedOptionalFields': sorted({'summary', 'comments', 'priority', 'notes', 'stopDate'} - set(unit['effective'])),
        'assessment': assessment,
        'nextAction': 'Resolve C1 findings and review C2 suggestions together. C3 defaults need no separate field approval. '
                      'Resolve matchingReview default candidates through the selected default workflow; '
                      'ask their questions only when no applicable default can be qualified. '
                      'Current tenant evidence and Core execution approval remain separate.',
    }


def accept_suggestions(data, fingerprint, accepted_fields):
    """Caller records the user's exact C2 acceptance, never infers it from prose.

    An edit requires a revised input/version and a fresh review fingerprint.
    Returned input is for local assessment only, not a loader payload or approval.
    """
    result = review(data)
    I.require(fingerprint == result['reviewFingerprint'], 'Review changed; review the revised values')
    I.require(isinstance(accepted_fields, list) and all(isinstance(f, str) for f in accepted_fields)
              and len(set(accepted_fields)) == len(accepted_fields)
              and set(accepted_fields) == set(data['suggestions']), 'Accept the exact disclosed suggestion set')
    I.require(not result['assessment']['units'][0]['errors'], 'Required input is unresolved')
    request = copy.deepcopy(data['request'])
    for field, suggestion in data['suggestions'].items():
        request['profiles'][0][field] = copy.deepcopy(suggestion['value'])
    return {'status': 'local_intake_reviewed', 'liveReady': False, 'executionEnabled': False,
            'reviewFingerprint': fingerprint, 'acceptedSuggestionFields': sorted(accepted_fields),
            'request': request, 'assessment': I.assess(request)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, help='Private assistant-normalized review JSON')
    parser.add_argument('--dry-run', required=True, action='store_true')
    args = parser.parse_args()
    try:
        with open(args.input) as stream:
            result = review(json.load(stream))
        print(json.dumps(result, indent=2))
        return 1 if result['status'] == 'needs_input' else 0
    except (ValueError, TypeError, KeyError, OSError):
        print(json.dumps({'status': 'blocked', 'liveReady': False, 'executionEnabled': False,
                          'failureClass': 'input validation', 'message': 'Invalid local intake review'}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
