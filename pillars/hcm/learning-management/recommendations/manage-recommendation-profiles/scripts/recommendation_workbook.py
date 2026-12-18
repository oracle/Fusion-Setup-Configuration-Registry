"""Pillar column selection; unchanged Core APIs own schema and XLSX writing."""
from pathlib import Path
import sys

import recommendation_contract as C


def section_rows(schema, request, *, native_key_mappings=None):
    return section_rows_many(schema, [request], native_key_mappings=native_key_mappings)


def section_rows_many(schema, requests, *, native_key_mappings=None):
    C.require(isinstance(requests, list) and 1 <= len(requests) <= 10,
              'Select one to ten independent profile requests')
    prepared = C.prepare(requests[0])
    keys = {requests[0]['importKey']}
    for request in requests[1:]:
        C.require(request.get('operation') == 'create' and requests[0].get('operation') == 'create',
                  'Multiple profiles are create-only')
        C.require(request.get('importKey') not in keys, 'Duplicate parent import key')
        keys.add(request['importKey'])
        for name, values in C.prepare(request).items():
            prepared.setdefault(name, []).extend(values)
    return map_prepared_rows(schema, prepared, native_key_mappings=native_key_mappings)


def map_prepared_rows(schema, prepared, *, native_key_mappings=None):
    """Map already validated pillar rows to the current Core template."""
    C.require(schema.discriminator == C.ROOT and schema.object_type == 'ADF_REST', 'Wrong loader BO or adapter')
    if prepared.get('personListAttachment'):
        import recommendation_native_files as native
        native.qualify_schema(schema, native_key_mappings)
    result = {}
    for section in schema.sections:
        name = section.discriminator
        C.require(name in (*prepared, *C.OPTIONAL_EMPTY_CHILDREN) and name not in result,
                  'Unknown or repeated loader section')
        columns = tuple(section.attribute_names)
        C.require(columns and len(columns) == len(set(columns)), 'Invalid template columns')
        values = prepared.get(name, [])
        if values:
            used = set().union(*(row.keys() for row in values))
            C.require(used <= set(columns), 'Supplied field is not in the live template')
            selected = tuple(k for k in columns if k in used)
            result[name] = (selected, tuple(tuple(row.get(k, '') for k in selected) for row in values))
        else:
            result[name] = (columns, None)
    C.require(set(prepared) <= set(result), 'Incomplete loader section hierarchy')
    return result


def prepare(schema, request, output, *, native_key_mappings=None):
    return prepare_many(schema, [request], output, native_key_mappings=native_key_mappings)


def prepare_maintenance(schema, proposal, scope, current, output, *, matching_evidence=None):
    """Use the same Core XLSX writer for a baseline-bound metadata update."""
    import recommendation_maintenance as maintenance
    prepared = maintenance.execution_rows(proposal, scope, current, matching_evidence=matching_evidence)
    return write_workbook(schema, map_prepared_rows(schema, prepared), output)


def prepare_maintenance_batch(schema, batch, scope, current_by_id, output, *, evidence_by_id=None):
    import recommendation_maintenance as maintenance
    rows = maintenance.batch_execution_rows(batch, scope, current_by_id, evidence_by_id=evidence_by_id)
    return write_workbook(schema, map_prepared_rows(schema, rows), output)


def prepare_many(schema, requests, output, *, native_key_mappings=None):
    return write_workbook(schema, section_rows_many(schema, requests, native_key_mappings=native_key_mappings), output)


def write_workbook(schema, rows, output):
    output = Path(output)
    C.require(not output.exists(), 'Preserve existing samples; select a new output file')
    repo = next(p for p in Path(__file__).resolve().parents if (p / 'schemas/skill-manifest.schema.json').exists())
    sys.path.insert(0, str(repo / 'pillars/hcm/learning-management/learning-management-common/scripts'))
    import learning_workbook
    learning_workbook.write_sample_workbook(schema, rows, output)
    return output
