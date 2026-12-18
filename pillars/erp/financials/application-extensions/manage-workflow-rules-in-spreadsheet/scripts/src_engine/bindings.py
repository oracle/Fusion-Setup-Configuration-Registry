"""Qualified product bindings, independent of template typing and task routing."""


def bind(meta, catalog):
    by_code, by_label, by_spreadsheet = {}, {}, {}
    for record in catalog['attributes']:
        code = record['objectCode'] + '.' + record['attributeCode']
        by_code.setdefault(code, []).append(record)
        by_spreadsheet.setdefault((record['objectCode'], record['displayName']), []).append(record)
        if record.get('factAlias'):
            by_label.setdefault(record['factAlias'] + '.' + record['displayName'], []).append(record)
    attrs, unavailable, evidence = {}, {}, {}
    for label, attribute in meta['attributes'].items():
        state = {'codeStatus': 'unknown', 'typeStatus': attribute.get('typeStatus', 'known'),
                 'declaredType': attribute['type'], 'typeSource': attribute.get('typeSource', attribute.get('source')),
                 'runtimeStatus': 'not_assessed'}
        evidence[label] = state
        if label in meta.get('ambiguous_labels', []):
            unavailable[label] = 'Ambiguous template label'
            state['codeStatus'] = 'conflicting'
            continue
        code = meta.get('template_code_bindings', {}).get(label)
        fact_label, _, attribute_label = label.partition('.')
        fact_code = meta.get('facts', {}).get(fact_label, {}).get('code')
        if code:
            matches = by_code.get(code, [])
        elif fact_code:
            matches = by_spreadsheet.get((fact_code, attribute_label), [])
        else:
            matches = by_label.get(label, [])
        if len(matches) != 1:
            unavailable[label] = 'Missing or ambiguous product binding; resolve before use'
            state['codeStatus'] = 'conflicting' if matches else 'unknown'
            continue
        record = matches[0]
        bound_code = record['objectCode'] + '.' + record['attributeCode']
        if len(by_code[bound_code]) != 1:
            unavailable[label] = 'Ambiguous product attribute code; resolve before use'
            state['codeStatus'] = 'conflicting'
            continue
        attrs[label] = {'code': bound_code, 'type': attribute['type'], 'source': record['source'],
                        'meaning': record['description']}
        state.update(codeStatus='known', code=bound_code, meaningSource=record['source'],
                     dictionaryDeclaredType=record.get('type'),
                     sheetExposure={sheet: 'known' if fact_label in allowed else 'not_applicable'
                                    for sheet, allowed in meta.get('factsAllowedBySheet', {}).items() if allowed is not None})
        restrictions = [r for r in catalog.get('runtimeRestrictions', []) if r['code'] == bound_code]
        if restrictions:
            state.update(runtimeStatus=restrictions[0]['status'], runtimeRestrictions=restrictions)
    return attrs, unavailable, evidence


def used_attributes(document):
    """References, including nested aggregate conditions and dataset columns."""
    used = set()
    def inspect(value):
        if isinstance(value, dict):
            for key, child in value.items():
                if key in {'label', 'assignee'} and isinstance(child, str):
                    used.add(child)
                if key in {'datasetRows', 'attributeOperatorMap'}:
                    rows = child if isinstance(child, list) else [child]
                    for row in rows:
                        if isinstance(row, dict):
                            used.update(row.keys() - {'approver', 'currency', 'conversionDate', 'conversionType'})
                inspect(child)
        elif isinstance(value, list):
            for child in value:
                inspect(child)
    inspect(document)
    return used


def restrictions_for(document, product, operation):
    return [dict(item, label=label) for label in sorted(used_attributes(document))
            for item in product.get('bindingEvidence', {}).get(label, {}).get('runtimeRestrictions', [])
            if operation in item['operations']]
