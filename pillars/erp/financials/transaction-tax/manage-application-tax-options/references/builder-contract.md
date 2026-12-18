# Application Tax Options task-owned builder contract

This task uses the builder's existing explicit schema-selection interface. The installed builder and its default schemas are not modified. The task profiles remove only the optional root classification property (and its required entry when present); every other base-schema constraint is retained. Schema identifiers/titles identify the task profile. Tax classification business fields and derived-transient field contracts are unchanged.

## Validation entry point

Resolve the installed `fscr-deliverable-builder` folder from the active skill installation, then run:

```bash
python3 <task-root>/scripts/validate_builder_contract.py \
  --builder-root <installed-builder-root> \
  --probe-runtime
```

Run the full regression suite, including the installed-builder integration controls, with:

```bash
FSCR_BUILDER_ROOT=<installed-builder-root> python3 -m unittest discover \
  -s <task-root>/tests -v
```

The command prints a combined JSON result and creates no artifact. It invokes both installed public validators with their supported `--schema` option:

- Adapter: `references/builder-contract/adapter.schema.json`, with the unchanged task semantic checks and optional offline runtime CLI probe.
- Test catalog: `references/builder-contract/catalog.schema.json`, with the unchanged cross-artifact task and supported-operation checks.

The profile is task-specific. Both artifacts must have task code `ZX_MANAGE_APPLICATION_TAX_OPTIONS`. It is not an alternate policy for other tasks, tenant content or upstream classified documents.

## Contract integrity

`references/builder-contract/profile.json` records the original schema paths and SHA-256 values, local schema hashes and task profile identity. The validator compares each local schema with a fresh copy of the installed base, allowing only:

1. Removal of the root `classification` entry from `required`, when present.
2. Removal of that root property from `properties`.
3. Task-profile `$id` and `title` metadata.

All other required properties, enums, constants, lengths, nested definitions, types and `additionalProperties` constraints must match exactly. Because the root still rejects additional properties, reintroducing the generated root label fails this profile. This avoids silently accepting stale generator metadata.

A changed installed schema or any broader task-schema relaxation blocks validation until the profile is reviewed and regenerated. An explicit trusted builder root is a host/developer setting; CSV/request data cannot select scripts. Only the two fixed public validator scripts are invoked, without a shell. Tool/schema links and escapes are rejected. The subprocesses ignore Python path overrides and the command never writes reports over input files.

## Regeneration and compatibility

Keep the generator's complete protocol, runtime, task/business mappings and test catalog. Remove only the two generated root metadata entries before validating this task's profile. Run the entry point above and the task regression suite before publication. Preserve the source register and real content provenance.

The currently bound default canonical schemas allow the root classification field to be omitted. The catalog also passes the default validator, while this task retains explicit profile selection and its stricter rejection of an undeclared root marking. Earlier versions requiring that metadata are outside the current hash binding. This is an explicit task-profile contract supported by the public CLI; generic workflows must select it as directed by this task's SKILL.md. It does not install a new global default or change schema/auditor code.

`VALID_BLOCKED` from the adapter is still a valid offline contract with unresolved live-campaign readiness; neither profile validation nor the runtime probe authorizes a load. Whole-MR auditing and complete semantic/security review remain separate requirements.
