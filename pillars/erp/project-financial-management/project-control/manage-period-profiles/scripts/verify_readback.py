#!/usr/bin/env python3
"""Compare independently acquired post-import state; no Fusion calls or job-status claims."""
import argparse
from collections import Counter
import json
from pathlib import Path
from artifact_io import PlanningEvidence, read_private_bytes, read_private_text

import prepare_import as preparer
import validate_import as validator


def compare(template, baseline, request, actual, *, environment, calendar_lookup=None,
            language_lookup=None, preparation_report=None):
    proposed, report = preparer.prepare(template, baseline, request, environment=environment,
                                   calendar_lookup=calendar_lookup, language_lookup=language_lookup)
    if language_lookup is not None:
        validator.require(isinstance(preparation_report, dict)
                          and isinstance(preparation_report.get('sourceLanguages'), list)
                          and all(isinstance(row, dict) for row in preparation_report['sourceLanguages']),
                          'ORIGINAL_LANGUAGE_RESOLUTION_REQUIRED')
        validator.require(preparation_report.get('requestSha256') == report['requestSha256'],
                          'ORIGINAL_LANGUAGE_REQUEST_MISMATCH')
        # A later catalog cannot reinterpret the original approved requested state.
        keys = ('profileIndex', 'code', 'source', 'policy', 'requestedChoice')
        binding = lambda rows: [{key: row.get(key) for key in keys} for row in rows]
        validator.require(binding(report['sourceLanguages']) == binding(preparation_report['sourceLanguages']),
                          'SOURCE_LANGUAGE_RESOLUTION_CHANGED')
    expected = validator.read_archive(proposed, environment=environment)
    before = validator.read_archive(baseline, environment=environment)
    after = validator.read_archive(actual, environment=environment)
    return _compare_packages(before, expected, after)


def _translation_copies(before, expected, after):
    """Recognize exact source-row copies; do not infer installed languages."""
    member = validator.TRANSLATION
    columns = before["headers"][member]
    existing = {row["Name"] for row in before["tables"][validator.PARENT]}
    created = {row["Name"] for row in expected["tables"][validator.PARENT]} - existing
    sources = {
        row[validator.LINK]: row for row in expected["tables"][member]
        if row[validator.LINK] in created and row["Language"] == row["SourceLang"]
    }
    identities = Counter(
        (row[validator.LINK], row["Language"]) for row in after["tables"][member]
    )
    copies = Counter()
    languages = Counter()
    for row in after["tables"][member]:
        source = sources.get(row[validator.LINK])
        language = row["Language"]
        if (
            source is not None
            and language != source["Language"]
            and 0 < len(language) <= 4
            and language.isascii() and language.isalnum()
            and identities[(row[validator.LINK], language)] == 1
            and all(row[column] == source[column] for column in columns if column != "Language")
        ):
            copies[tuple(row[column] for column in columns)] += 1
            languages[language] += 1
    return copies, languages


def _compare_packages(before, expected, after):
    """Compare captured contents only; this does not qualify acquisition or inputs."""
    validator.require(
        after["release"] == before["release"] == expected["release"]
        and after["headers"] == before["headers"] == expected["headers"],
        "READBACK_SCHEMA_MISMATCH",
    )
    copies, languages = _translation_copies(before, expected, after)
    errors = []
    baseline_matched = True
    requested_matched = True
    for member in validator.FIELDS:
        columns = before["headers"][member]

        def rows(values):
            return Counter(tuple(row[column] for column in columns) for row in values)

        original = rows(before["tables"][member])
        requested = rows(expected["tables"][member])
        wanted = original + requested
        if member == validator.TRANSLATION:
            wanted += copies
        got = rows(after["tables"][member])
        baseline_matched = baseline_matched and not (original - got)
        requested_matched = requested_matched and not (requested - got)
        missing, unexpected = wanted - got, got - wanted
        if missing or unexpected:
            errors.append(
                dict(
                    member=member,
                    missingOrChangedRows=sum(missing.values()),
                    unexpectedOrChangedRows=sum(unexpected.values()),
                )
            )
    return dict(
        taskCode=validator.TASK,
        status="mismatch" if errors else "matched",
        profileCount=len(expected["tables"][validator.PARENT]),
        preservation="all_baseline_rows_matched" if baseline_matched else "mismatch",
        requestedState="all_requested_rows_matched" if requested_matched else "mismatch",
        errors=errors,
        comparisonPolicy="exact_rows_with_additional_source_translation_copies",
        additionalTranslationCopies=[
            dict(language=language, rowCount=count)
            for language, count in sorted(languages.items())
        ],
        languageCatalogValidation="not_checked",
        jobStatus="not_checked",
        evidenceScope="Supplied export contents only; owning workflow must verify independent acquisition, target, freshness, terminal import status and row errors.",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("template", "baseline", "request", "readback"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--calendar-lookup", required=True, type=Path)
    parser.add_argument("--language-lookup", type=Path)
    parser.add_argument("--preparation-report", type=Path,
                        help="Original preparation report; required when a language catalog is used.")
    parser.add_argument("--project-root", type=Path, required=True)
    args = parser.parse_args()
    try:
        with PlanningEvidence(args.project_root, "PJO_MANAGE_PERIOD_PROFILES") as evidence:
            snapshots = evidence.snapshot({'baseline': args.baseline, 'calendar_lookup': args.calendar_lookup, 'language_lookup': args.language_lookup, 'preparation_report': args.preparation_report, 'readback': args.readback, 'request': args.request, 'template': args.template})
            report = compare(
                snapshots['template'],
                snapshots['baseline'],
                json.loads(snapshots['request'].decode('utf-8')),
                snapshots['readback'],
                environment=args.environment,
                calendar_lookup=json.loads(snapshots['calendar_lookup'].decode('utf-8')),
                language_lookup=json.loads(snapshots['language_lookup'].decode('utf-8')) if args.language_lookup else None,
                preparation_report=json.loads(snapshots['preparation_report'].decode('utf-8')) if args.preparation_report else None,
            )
            print(json.dumps(report, indent=2))
            return 0 if report["status"] == "matched" else 1
    except (ValueError, OSError, TypeError, KeyError, OverflowError) as exc:
        print(
            json.dumps(
                dict(
                    status="blocked",
                    failureClass=validator.failure_class(exc),
                    code=(
                        str(exc)
                        if isinstance(exc, validator.ContractError)
                        else "INPUT_OR_ARTIFACT_PERSISTENCE_FAILURE"
                    ),
                )
            )
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
