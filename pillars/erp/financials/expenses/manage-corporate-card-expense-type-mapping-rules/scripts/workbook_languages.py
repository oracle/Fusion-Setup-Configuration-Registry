"""Return workbook reference choices bound to an existing local FSM baseline."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from workbook_intake import TARGET, TYPE, description_languages, read_package, references, sha, source_scope


def verified_installed_choices(args, baseline_hash):
    from create_grouping import language_choices
    from setup_source import trusted_repository

    trusted_repository(args.repository)
    directory = args.installed_capture.resolve()
    if directory != args.installed_capture.absolute():
        raise ValueError('Installed-language capture path must be canonical')
    resolver = Path(__file__).resolve().with_name('refresh_installed_languages.py')
    if resolver.is_symlink() or not resolver.is_file():
        raise ValueError('Installed-language verifier is missing or linked')
    completed = subprocess.run(
        [sys.executable, '-B', str(resolver), '--verify-capture',
         '--repo', str(args.repository), '--project', str(args.project),
         '--properties', str(args.properties), '--environment', args.environment,
         '--baseline', args.baseline, '--output', str(directory)],
        capture_output=True, text=True, timeout=30, check=False,
    )
    if completed.returncode:
        raise ValueError('Installed-language capture could not be verified')
    proof = json.loads(completed.stdout)
    snapshot = directory / 'snapshot.json'
    raw = snapshot.read_bytes()
    if (proof.get('status') != 'verified_capture_integrity'
            or proof.get('transport') != 'core_standard_rest'
            or proof.get('serverReadCapabilityObserved') is not True
            or proof.get('sourceUse') != 'actual-preparation'
            or proof.get('baselineSha256') != baseline_hash
            or proof.get('snapshotPath') != str(snapshot)
            or proof.get('snapshotSha256') != hashlib.sha256(raw).hexdigest()):
        raise ValueError('Installed-language capture lacks live evidence for this baseline')
    languages, issue = language_choices(json.loads(raw), args.environment, baseline_hash)
    if issue:
        raise ValueError(issue)
    return sorted(languages)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', required=True)
    parser.add_argument('--environment', required=True)
    parser.add_argument('--expected-sha256', required=True)
    parser.add_argument('--references', type=Path)
    for name in ('installed-capture', 'repository', 'project', 'properties'):
        parser.add_argument('--'+name, type=Path)
    args = parser.parse_args()
    before = sha(args.baseline)
    if before != args.expected_sha256:
        raise ValueError('Baseline changed before language discovery')
    baseline = read_package(args.baseline, args.environment)
    choices = description_languages(baseline)
    result = {'baselineSha256': before, 'ruleLanguages': choices}
    if args.references is not None:
        snapshot = json.loads(args.references.read_bytes())
        types, source_codes, mapping_targets, dated = references(snapshot, args.environment, before)
        if dated[TARGET]:
            parser.exit(2, 'Default and source-code choices require verified Fusion date context.\n')
        scope = source_scope(snapshot)
        selected = [scope] if scope else list(types)
        result.update(types=[types[name] for name in selected],
                      sourceCodes={name: list(source_codes[name].values()) for name in selected},
                      cardExpenseTypes=list(mapping_targets.values()),
                      defaultCardExpenseTypes=list(source_codes[TARGET].values()),
                      sourceLookupType=scope)
        if scope:
            result['ruleLanguages'] = [row for row in choices if row['SourceLookupType'] == scope]
    if args.installed_capture:
        if not (result.get('sourceLookupType') and args.repository and args.project and args.properties):
            parser.error('Installed languages require the scoped lookup evidence and selected repository, project and profile')
        result['installedLanguages'] = verified_installed_choices(args, before)
        result['existingRuleNames'] = sorted(row['MapTypeCode'] for row in baseline[TYPE]
                                             if row['FromLookupType'] == result['sourceLookupType'])
    if sha(args.baseline) != before:
        raise ValueError('Baseline changed during language discovery')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
