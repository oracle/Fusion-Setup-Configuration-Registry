#!/usr/bin/env python3
"""Plan name-based flow-task additions from explicit chains; no network or writes.

FSCR interprets the prompt and supplies the normalized contract documented in
../ora-resource/ora_input_validation.md, Planner Input Contract. JSON is read from stdin (default) or --input.
The result is JSON on stdout; invalid input returns no partial lines and exit 2.
"""
from __future__ import annotations

import argparse
from collections import Counter
import heapq
import json
from pathlib import Path
import sys


class PlanError(ValueError):
    """A missing or contradictory planning input."""


def require(condition, message):
    if not condition:
        raise PlanError(message)


def name(value, label):
    require(isinstance(value, str) and bool(value.strip()), f"{label} must be a nonblank string")
    require(not any(c in value for c in "|\r\n\x00"), f"{label} contains a DAT delimiter or control character")
    return value  # Preserve case, spaces and punctuation; never normalize names.


def names(values, label):
    require(isinstance(values, list), f"{label} must be an array")
    return [name(v, label) for v in values]


def acyclic(nodes, edges):
    outgoing = {n: set() for n in nodes}
    incoming = dict.fromkeys(nodes, 0)
    for a, b in edges:
        require(a != b, f"Self-link: {a}")
        if b not in outgoing[a]:
            outgoing[a].add(b)
            incoming[b] += 1
    ready = [n for n in nodes if incoming[n] == 0]
    visited = 0
    while ready:
        a = ready.pop()
        visited += 1
        for b in outgoing[a]:
            incoming[b] -= 1
            if incoming[b] == 0:
                ready.append(b)
    require(visited == len(nodes), "Cycle or contradictory task ordering in hierarchy/request")


def plan(document):
    require(isinstance(document, dict), "Input must be an object")
    require(document.get("schemaVersion") == "1.0", "schemaVersion must be 1.0")
    flow = document.get("flow")
    hierarchy = document.get("existingHierarchy")
    require(isinstance(flow, dict) and isinstance(hierarchy, dict), "flow and existingHierarchy are required objects")
    flow_name = name(flow.get("name"), "flow.name")
    ldg = flow.get("legislativeDataGroupName")
    require(ldg is None or isinstance(ldg, str) and bool(ldg.strip()), "LDG must be a nonblank name or null for a global flow")
    require(hierarchy.get("complete") is True, "Retrieve all hierarchy pages and nested collections before planning")
    require(hierarchy.get("flowName") == flow_name, "Hierarchy flow does not match the selected flow")
    require("legislativeDataGroupName" in hierarchy and "legislativeDataGroupName" in flow,
            "Declare legislativeDataGroupName explicitly, including null for a global flow")
    require(hierarchy["legislativeDataGroupName"] == ldg, "Hierarchy LDG does not match the selected LDG")
    existing = names(hierarchy.get("tasks"), "existingHierarchy.tasks")
    additions = names(document.get("newTasks"), "newTasks")
    require(bool(additions), "At least one new task is required")
    duplicates = [n for n, count in Counter(existing + additions).items() if count > 1]
    require(not duplicates, f"Duplicate or ambiguous task-instance names: {duplicates}")
    existing_set, new_set = set(existing), set(additions)
    all_names = existing_set | new_set
    start = name(hierarchy.get("startTaskName"), "startTaskName")
    end = name(hierarchy.get("endTaskName"), "endTaskName")
    require(start != end and start in existing_set and end in existing_set, "Distinct existing Start and End tasks are required")
    raw_edges = hierarchy.get("edges")
    require(isinstance(raw_edges, list), "existingHierarchy.edges must contain the complete existing connections")
    edges = set()
    for edge in raw_edges:
        require(isinstance(edge, list) and len(edge) == 2, "Each hierarchy edge must be [from, to]")
        a, b = edge
        require(isinstance(a, str) and isinstance(b, str) and a in existing_set and b in existing_set,
                "Hierarchy edge references an unknown task")
        require(a != end and b != start, "End cannot have outgoing edges; Start cannot have incoming edges")
        edges.add((a, b))
    acyclic(existing, edges)
    chains = document.get("chains")
    require(isinstance(chains, list) and bool(chains), "Explicit baseline and optional parallel chains are required")
    definitions, chain_ids, requested_edges = {}, set(), set()
    normalized = []
    for index, chain in enumerate(chains):
        require(isinstance(chain, dict), "Each chain must be an object")
        chain_id = name(chain.get("id"), "chain.id")
        require(chain_id not in chain_ids, f"Duplicate chain ID: {chain_id}")
        chain_ids.add(chain_id)
        kind = chain.get("kind")
        require(kind in ("baseline", "parallel"), "chain.kind must be baseline or parallel")
        path = names(chain.get("nodes"), "chain.nodes")
        require(len(path) >= 3, f"Chain {chain_id} needs From, new task(s), and To")
        require(len(path) == len(set(path)), f"Self-link or repeated task in chain {chain_id}")
        require(all(n in all_names for n in path), f"Missing task reference in chain {chain_id}")
        require(end not in path[:-1] and start not in path[1:], "Start/End roles are reversed")
        require(any(n in new_set for n in path[1:-1]), f"Chain {chain_id} adds no tasks")
        for position, task in enumerate(path[1:-1], 1):
            if task in new_set:
                require(task not in definitions, f"New task {task} is defined in multiple chains; shared new anchors belong at chain boundaries")
                definitions[task] = (chain_id, index, position, path)
        requested_edges.update(zip(path, path[1:]))
        normalized.append((kind, chain_id))
    require(sum(kind == "baseline" for kind, _ in normalized) == 1, "Select exactly one explicit baseline chain")
    require(set(definitions) == new_set, "Every new task must occur inside exactly one defining chain with From and To")
    # Existing connections are retained for cycle checks; insertions do not invent
    # reverse edges. This checks the whole flow, including unrelated branches.
    acyclic(all_names, edges | requested_edges)

    prerequisites = {}
    for task, (_, _, position, path) in definitions.items():
        deps = {path[position - 1]} & new_set
        # A new exit anchor must already be available, unless a current existing
        # downstream anchor on this same chain supplies the temporary child.
        downstream = path[position + 1:]
        if not any(n in existing_set for n in downstream):
            deps.add(downstream[-1])
        prerequisites[task] = deps
    kind_by_id = {cid: kind for kind, cid in normalized}

    def priority(task):
        cid, index, position, _ = definitions[task]
        return (0 if kind_by_id[cid] == "baseline" else 1, index, position, task)

    remaining = {t: set(deps) for t, deps in prerequisites.items()}
    ready = [priority(t) for t, deps in remaining.items() if not deps]
    heapq.heapify(ready)
    processed, lines = set(), []
    while ready:
        task = heapq.heappop(ready)[-1]
        cid, _, position, path = definitions[task]
        parent = path[position - 1]
        require(parent in existing_set | processed, f"Parent task is not available: {parent}")
        requested_child = path[position + 1]
        if requested_child in existing_set | processed:
            child = requested_child
        else:
            child = next((n for n in path[position + 1:] if n in existing_set), None)
        require(child is not None, f"No unique existing downstream child on chain {cid} for {task}")
        deps = prerequisites[task] | ({parent, child} & processed)
        lines.append({"order": len(lines) + 1, "task": task,
                      "parentNodeName": parent, "childNodeName": child,
                      "chainId": cid, "dependsOn": [r["order"] for r in lines if r["task"] in deps]})
        processed.add(task)
        for following, pending in remaining.items():
            if task in pending:
                pending.remove(task)
                if not pending and following not in processed:
                    heapq.heappush(ready, priority(following))
    require(processed == new_set, "Creation dependencies cannot be ordered; clarify chain anchors")
    capabilities = document.get("loadContract", {})
    require(isinstance(capabilities, dict), "loadContract must be an object")
    for key, value in capabilities.items():
        require(key in {"orderedProcessing", "sameLoadReferences", "stopDependentsOnFailure"}
                and isinstance(value, bool), "loadContract supports only the documented boolean capability fields")
    dependent = any(line["dependsOn"] for line in lines)
    missing = [key for key in ("orderedProcessing", "sameLoadReferences", "stopDependentsOnFailure")
               if dependent and capabilities.get(key) is not True]
    return {"status": "planned", "schemaVersion": "1.0", "flow": flow,
            "lines": lines, "requestedEdges": [list(e) for e in sorted(requested_edges)],
            "executionReadiness": {"status": "blocked" if missing else "ready_for_loader_validation",
                                   "missingCapabilities": missing},
            "notice": "Planning only: no DAT serialization, connection rewiring, submission or approval. Backend owns execution behavior."}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="-", help="JSON input file, or - for stdin (default)")
    args = parser.parse_args(argv)
    try:
        if args.input == "-":
            document = json.load(sys.stdin)
        else:
            document = json.loads(Path(args.input).read_text(encoding="utf-8"))
        result = plan(document)
    except (PlanError, OSError, ValueError) as error:
        print(json.dumps({"status": "blocked", "issues": [str(error)], "lines": []}, ensure_ascii=False))
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
