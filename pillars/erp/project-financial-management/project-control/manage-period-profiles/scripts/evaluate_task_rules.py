#!/usr/bin/env python3
"""Evaluate Period Profiles rules on the final immutable ZIP for core Task Hook."""
import argparse
from artifact_io import write_private_bytes, read_private_bytes, read_private_text
import json
import hashlib
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

REPOSITORY = Path(__file__).resolve().parents[6]
import validate_import as validator
import prepare_import as preparer
from qualify_export_evidence import inside, digest, check_qualification


def require(condition, code):
    if not condition:
        raise ValueError(code)


def load_graph():
    """Load this skill's compiled nodes and verify their exact source rows before evaluation."""
    folder = Path(__file__).resolve().parents[1] / "ora-resource"
    registry = json.loads((folder / "ora_rule_registry.json").read_text())
    tasks = [
        task for task in registry["tasks"] if task.get("task_code") == validator.TASK
    ]
    require(
        len(tasks) == 1 and tasks[0]["readiness"]["status"] == "ready",
        "TASK_GRAPH_NOT_READY",
    )
    task = tasks[0]
    sources = {}
    for node in task["nodes"]:
        source = node["source"]
        require(
            source["file"]
            in {
                "ora_input_validation.md",
                "ora_reference_lookups.md",
                "ora_dependency_readiness.md",
                "ora_defaulting_rules.md",
                "ora_design_enforcement.md",
                "ora_error_handling.md",
            },
            "UNEVALUATED_RULE_SOURCE",
        )
        content = (folder / source["file"]).read_text()
        require(
            type(source.get("line")) is int
            and 0 < source["line"] <= len(content.splitlines()),
            "STALE_RULE_SOURCE",
        )
        row = [
            cell.strip()
            for cell in content.splitlines()[source["line"] - 1].split("|")[1:-1]
        ]
        expected = [
            node["id"],
            node["node_type"],
            str(node["sequence"]),
            node["action_type"],
            ";".join(
                outcome + "->" + target
                for outcome, target in node["transitions"].items()
            )
            or "none",
            ",".join(node["prerequisites"]) or "none",
            node["on_failure"],
            node["applies_when"],
        ]
        require(
            row == expected
            and "## Task Nodes" in content
            and source["anchor"] == "task-nodes",
            "STALE_RULE_SOURCE",
        )
        sources[source["file"]] = hashlib.sha256(content.encode()).hexdigest()
    return dict(task=task, sources=sources)


def preflight(args):
    require(
        re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", args.project_id)
        and args.project_id != "_template",
        "INVALID_PROJECT_ID",
    )
    project = REPOSITORY / "project" / args.project_id
    require(not project.is_symlink(), "SYMLINK_PATH_UNSUPPORTED")
    source = inside(args.archive, project / "artifacts")
    require(source.is_file() and source.suffix == ".zip", "NATIVE_ZIP_REQUIRED")
    task_context = inside(args.task_context, project)
    require(
        task_context
        == project.resolve() / "artifacts/shared/runbook/current/task-context.json",
        "CANONICAL_TASK_CONTEXT_REQUIRED",
    )
    state = json.loads(
        read_private_text(inside(project / "state/project-state.json", project))
    )
    binding = state.get("runbook_control", {})
    require(
        state.get("project_id") == args.project_id
        and binding.get("status") == "active",
        "ACTIVE_PROJECT_RUNBOOK_REQUIRED",
    )
    target = urlsplit(args.environment)
    require(
        target.scheme == "https"
        and target.hostname
        and not target.username
        and not target.password
        and target.path in ("", "/")
        and not target.query
        and not target.fragment,
        "HTTPS_TARGET_ORIGIN_REQUIRED",
    )
    require(
        binding.get("server_url", "").rstrip("/") == args.environment.rstrip("/"),
        "PROJECT_TARGET_MISMATCH",
    )
    run_id = str(binding.get("active_runbook_ref", ""))
    require(
        re.fullmatch(r"[1-9][0-9]*", run_id) and int(run_id) <= 9223372036854775807,
        "ACTIVE_PROJECT_RUNBOOK_REQUIRED",
    )
    selection = json.loads(read_private_text(task_context))
    require(
        isinstance(selection, dict) and isinstance(selection.get("tasks"), list),
        "TASK_SELECTION_REQUIRED",
    )
    selected = [
        row
        for row in selection["tasks"]
        if isinstance(row, dict) and row.get("sequence") == args.sequence
    ]
    require(
        len(selected) == 1 and selected[0].get("task_code") == validator.TASK,
        "TASK_SELECTION_REQUIRED",
    )
    # Core owns preflight/envelope parsing, authentication and live privilege checks.
    # The caller supplies the final immutable artifact digest established by core.
    require(isinstance(args.archive_sha256, str)
            and re.fullmatch(r"[0-9a-f]{64}", args.archive_sha256), "FINAL_ARCHIVE_DIGEST_REQUIRED")
    content = read_private_bytes(source)
    require(hashlib.sha256(content).hexdigest() == args.archive_sha256, "FINAL_ARCHIVE_DIGEST_MISMATCH")
    actual = validator.read_archive(content, environment=args.environment)
    template = read_private_bytes(inside(args.template, project / "exports"))
    baseline = read_private_bytes(inside(args.baseline, project / "exports"))
    request = json.loads(read_private_text(inside(args.request, project / "artifacts")))
    lookup = json.loads(read_private_text(inside(args.calendar_lookup, project / "artifacts")))
    language_lookup = (json.loads(read_private_text(inside(args.language_lookup, project / "artifacts")))
                       if getattr(args, "language_lookup", None) else None)
    from calendar_lookup import checked_rows
    checked_rows(lookup, args.environment)
    prepared, preparation = preparer.prepare(
        template, baseline, request, environment=args.environment, calendar_lookup=lookup,
        language_lookup=language_lookup,
    )
    schema = validator.read_archive(template, environment=args.environment)
    qualification = json.loads(
        read_private_text(inside(args.export_evidence, project / "artifacts"))
    )
    evidence = dict(
        environment=args.environment,
        project_id=args.project_id,
        request=request,
        qualification=qualification,
        graph=load_graph(),
        zip_hashes={
            "template": hashlib.sha256(template).hexdigest(),
            "baseline": hashlib.sha256(baseline).hexdigest(),
        },
        calendar_choice=preparer.calendar_choices(request),
        calendar_lookup=lookup,
        language_lookup=language_lookup,
        source_languages=preparation["sourceLanguages"],
        template=schema,
        baseline=validator.read_archive(baseline, environment=args.environment),
        expected=validator.read_archive(prepared, environment=args.environment),
        actual=actual,
        archive_sha256=args.archive_sha256,
        sequence=args.sequence,
    )
    check_qualification(qualification, evidence)
    return source, task_context, evidence


class TaskEvaluator:
    def __init__(self, evidence):
        self.evidence = evidence
        self.node_results = []

    def evaluate(self, route_plan, actual):
        """Evaluate only the selected installed Task Hook plan and unchanged archive."""
        require(isinstance(route_plan, dict) and route_plan.get("route") == "data-load", "TASK_HOOK_ROUTE_REQUIRED")
        plan = route_plan.get("taskValidation")
        require(isinstance(plan, dict), "TASK_HOOK_PLAN_REQUIRED")
        require(type(plan.get("sequence")) is int and plan.get("taskCode") == validator.TASK
                and plan.get("taskName") == "Manage Period Profiles"
                and plan.get("executionRoute") == "data-loader"
                and plan.get("sequence") == self.evidence["sequence"], "TASK_HOOK_IDENTITY_MISMATCH")
        require(plan.get("taskValidationStatus") == "ready", "TASK_GRAPH_NOT_READY")
        task, source_hashes = (
            self.evidence["graph"]["task"],
            self.evidence["graph"]["sources"],
        )
        nodes = {node["id"]: node for node in task["nodes"]}
        resources = plan.get("ruleResources")
        expected_resources = {}
        for node in task["nodes"]:
            if node["node_type"] != "terminal":
                expected_resources.setdefault(node["source"]["file"], []).append(
                    dict(
                        id=node["id"],
                        sequence=node["sequence"],
                        actionType=node["action_type"],
                        appliesWhen=node["applies_when"],
                        prerequisites=node["prerequisites"],
                        transitions=node["transitions"],
                    )
                )
        require(
            isinstance(resources, list)
            and len(resources) == len(expected_resources)
            and [resource["file"] for resource in resources] == list(expected_resources)
            and all(
                resource.get("nodes") == expected_resources[resource["file"]]
                for resource in resources
            ),
            "UNEVALUATED_RULE_SOURCE_OR_NODE",
        )
        expected = self.evidence["expected"]

        def inputs():
            return validator.check_new_profiles(
                actual, self.evidence["calendar_choice"], self.evidence["calendar_lookup"]
            )

        def lookups():
            from calendar_lookup import checked_rows
            checked_rows(self.evidence["calendar_lookup"], self.evidence["environment"])
            qualified = check_qualification(
                self.evidence["qualification"], self.evidence
            )
            validator.check_baseline(
                actual, self.evidence["baseline"], self.evidence["template"]
            )
            languages = check_language_resolution(self.evidence)
            translations = actual["tables"][validator.TRANSLATION]
            by_name = {row[validator.LINK]: row for row in translations}
            requests = preparer.create_requests(self.evidence["request"])
            require(all(by_name[item["header"]["Name"]]["Language"] == resolved["code"]
                        == by_name[item["header"]["Name"]]["SourceLang"]
                        for item, resolved in zip(requests, languages)),
                    "FINAL_SOURCE_LANGUAGE_CHANGED")
            return dict(
                exports=qualified,
                resolvers={
                    "resolve_period_profile_calendar": validator.check_new_profiles(actual, self.evidence["calendar_choice"], self.evidence["calendar_lookup"]),
                    "find_period_profile_by_exact_name": dict(
                        matchCount=0, collisionCheck="passed"
                    ),
                    "resolve_period_profile_source_language": dict(
                        status="passed" if self.evidence.get("language_lookup") is not None
                        else "not_applicable_explicit_export_code", resolutions=languages),
                    "resolve_period_profile_languages": [dict(
                        profileIndex=index, Language=row["Language"], SourceLang=row["SourceLang"],
                        pairEvidence="demonstrated_in_qualified_baseline")
                        for index, row in enumerate(translations, start=1)],
                },
            )

        def dependencies():
            require("PP_LOOKUPS" in completed, "DEPENDENCY_EVIDENCE_MISSING")
            return dict(
                profile="verified_absent",
                sourceLanguage="demonstrated_in_qualified_baseline",
            )

        def defaults():
            require(
                actual["tables"][validator.DETAIL]
                == expected["tables"][validator.DETAIL]
                and all(
                    row["PreDefinedFlag"] == "N"
                    for row in actual["tables"][validator.PARENT]
                ),
                "FINAL_DEFAULTS_CHANGED",
            )
            return dict(
                classification="N",
                positionsAndBoundaries="matched_retained_request",
                sourceLanguages=check_language_resolution(self.evidence),
                changes=[],
            )

        def design():
            validator.validate_package(
                actual,
                calendar_choice=self.evidence["calendar_choice"],
                calendar_lookup=self.evidence["calendar_lookup"],
                baseline=self.evidence["baseline"],
                template=self.evidence["template"],
            )
            require(
                actual["headers"] == expected["headers"]
                and actual["tables"] == expected["tables"],
                "FINAL_REQUEST_CHANGED",
            )
            return dict(
                operation="create",
                requestSha256=digest(self.evidence["request"]),
                preservedState="no_existing_rows_submitted",
            )

        def gate():
            check_qualification(self.evidence["qualification"], self.evidence)
            check_language_resolution(self.evidence)
            return dict(
                targetBinding="matched",
                qualification="current",
                preview="not_yet_requested",
            )

        checks = {
            "PP_INPUT": ("validate_input", inputs),
            "PP_LOOKUPS": ("reference_lookup", lookups),
            "PP_DEP": ("resolve_dependency", dependencies),
            "PP_DEFAULT": ("apply_default", defaults),
            "PP_DESIGN": ("design_enforcement", design),
            "PP_GATE": ("execution_gate", gate),
        }
        require(
            len(nodes) == len(task["nodes"])
            and set(nodes) == set(checks) | {"PP_READY", "PP_ERROR", "RETURN_ISSUES"},
            "UNEVALUATED_GRAPH_NODE",
        )
        completed, records, failure = set(), [], None
        current = task["start_node"]
        while current:
            require(
                current in nodes
                and current not in {record["id"] for record in records},
                "INVALID_GRAPH_TRANSITION",
            )
            node = nodes[current]
            require(
                set(node["prerequisites"]) <= completed, "NODE_PREREQUISITE_NOT_PASSED"
            )
            if current in checks:
                action, check = checks[current]
                require(node["action_type"] == action, "UNEVALUATED_NODE_ACTION")
                try:
                    values = check()
                    outcome = "passed"
                    completed.add(current)
                except (ValueError, KeyError, TypeError) as exc:
                    failure = (
                        str(exc)
                        if re.fullmatch(r"(?:PROFILE_[0-9]+: )?[A-Z][A-Z0-9_]{0,100}", str(exc))
                        else "INVALID_TASK_EVIDENCE"
                    )
                    values, outcome = dict(code=failure), "issues"
            elif current == "PP_ERROR":
                require(
                    failure is not None and node["action_type"] == "error_handler",
                    "UNEVALUATED_ERROR_NODE",
                )
                values, outcome = (
                    dict(
                        code=failure,
                        nextAction="Correct evidence or input before fresh task validation and preview.",
                    ),
                    "recorded",
                )
                completed.add(current)
            else:
                require(
                    node["node_type"] == "terminal" and not node["transitions"],
                    "INVALID_TERMINAL_NODE",
                )
                values, outcome = (
                    dict(result="blocked" if failure else "ready_for_preview"),
                    "terminal",
                )
            records.append(
                dict(
                    id=current,
                    source=node["source"]["file"],
                    action=node["action_type"],
                    outcome=outcome,
                    evidence=values,
                    sourceSha256=source_hashes[node["source"]["file"]],
                )
            )
            if node["node_type"] == "terminal":
                break
            require(outcome in node["transitions"], "UNDECLARED_NODE_OUTCOME")
            current = node["transitions"][outcome]
        self.node_results = records
        require(
            records[-1]["id"] == ("RETURN_ISSUES" if failure else "PP_READY"),
            "UNEVALUATED_GRAPH_TERMINAL",
        )
        if failure:
            raise validator.ContractError(failure)
        require(set(checks) <= completed, "UNEVALUATED_GRAPH_NODE")
        results = []
        for resource in resources:
            evaluated = [
                record for record in records if record["source"] == resource["file"]
            ]
            require(bool(evaluated), "UNEVALUATED_RULE_SOURCE")
            results.append(
                dict(
                    source=resource["file"],
                    status="passed",
                    changes=[],
                    issues=[
                        dict(
                            severity="info",
                            message=record["id"]
                            + ":"
                            + record["outcome"]
                            + " evidenceSha256="
                            + digest(record),
                        )
                        for record in evaluated
                    ],
                )
            )
        return results


def check_language_resolution(evidence):
    resolved = preparer.resolve_languages(evidence["request"], evidence.get("language_lookup"),
                                          environment=evidence["environment"])
    require(resolved == evidence.get("source_languages"), "SOURCE_LANGUAGE_RESOLUTION_CHANGED")
    return resolved


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-id", required=True)
    for name in ("archive", "template", "baseline", "request", "task-context", "route-plan", "export-evidence", "calendar-lookup", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--archive-sha256", required=True,
                        help="Digest of the final immutable upload artifact verified by the owning Data Loader.")
    parser.add_argument("--language-lookup", type=Path)
    parser.add_argument("--sequence", type=int, required=True)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--dry-run", action="store_true",
                        help="Evaluate locally and report without writing the output; never calls Fusion.")
    args = parser.parse_args()
    evaluator = None
    try:
        project = REPOSITORY / "project" / args.project_id
        output = inside(args.output, project / "artifacts")
        require(not output.exists() and output.parent.is_dir(), "NEW_TASK_RESULT_REQUIRED")
        source, task_context, evidence = preflight(args)
        route_plan = json.loads(read_private_text(inside(args.route_plan, project / "artifacts")))
        evaluator = TaskEvaluator(evidence)
        results = evaluator.evaluate(route_plan, evidence["actual"])
        report = dict(status="passed", taskCode=validator.TASK, taskName="Manage Period Profiles",
                      sequence=args.sequence, archiveSha256=evidence["archive_sha256"],
                      requestSha256=digest(evidence["request"]), ruleResults=results,
                      taskRuleEvidence=evaluator.node_results,
                      sourceLanguages=check_language_resolution(evidence),
                      nextAction="Return evaluated ruleResults and archiveSha256 to core.data-loader.task-hook build-data-load-preview; approval and execution remain with core.")
        if not args.dry_run:
            write_private_bytes(output, (json.dumps(report, indent=2, ensure_ascii=False) + "\n").encode('utf-8'))
        print(json.dumps(dict(status="passed", outputWritten=not args.dry_run,
                              output=str(output), archiveSha256=evidence["archive_sha256"],
                              sourceLanguages=report["sourceLanguages"], submissionStarted=False)))
        return 0
    except (ValueError, OSError, KeyError, TypeError) as exc:
        code = str(exc)
        code = code if re.fullmatch(r"(?:PROFILE_[0-9]+: )?[A-Z][A-Z0-9_]{0,100}", code) else "TASK_RULE_EVALUATION_FAILED"
        print(json.dumps(dict(status="blocked", stage="task-rule-evaluation", code=code,
                              failureClass=validator.failure_class(exc),
                              taskRuleEvidence=evaluator.node_results if evaluator else [],
                              submissionStarted=False,
                              nextAction="Correct the reported input/evidence before fresh Task Hook validation and preview.")))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
