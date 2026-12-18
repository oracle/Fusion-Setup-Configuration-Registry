"""Qualify current loader and REST metadata without authorizing execution."""
import learning_resource_template as templates
from instructor_vilt_contract import (RESOURCE, CHILD, WRITABLE, DERIVED_REFERENCES, NATIVE_PROVIDER_INPUTS, require)

def loader_derivations(schema):
    """Recognize live declared references; authoring JSON alone cannot enable them."""
    details = {templates.metadata.normalize_attribute_name(a.get('AttributeName', '')): a
               for a in schema.attributes.get(CHILD, ())}
    for native, keys in DERIVED_REFERENCES.items():
        detail = details.get(native, {})
        actual = templates.metadata.user_key_attribute_names(detail)
        if (str(detail.get('AttributeMapKeyReferenceType') or '').upper() != 'FOREIGN_KEY'
                or str(detail.get('UserKeyListCountNew') or '') != '1'
                or len(actual) != len(keys) or set(actual) != set(keys)):
            return False
    return True


def source_contract(schema, metadata):
    attrs = {a['name']: a for a in metadata.get('children', {}).get(CHILD, {}).get('attributes', [])}
    if (all(attrs.get(name, {}).get('updatable') is True for name in WRITABLE)
            and not any(a.get('inputRequired') is True and a['name'] not in WRITABLE for a in attrs.values())):
        return 'public_numbers'
    if loader_derivations(schema):
        return 'loader_derived'
    # The product view link maps parent instructorId1 to child instructorId.
    # Pass the selected provider's ID; the parent's public number is URL context,
    # not the child's native instructor ID. See instructor-vilt-loader-source.md.
    details = {templates.metadata.normalize_attribute_name(a.get('AttributeName', '')): a
               for a in schema.attributes.get(CHILD, ())}
    native_references = [details.get(name, {}) for name in DERIVED_REFERENCES]
    if (schema.discriminator == RESOURCE
            and schema.components.get(CHILD, {}).get('ParentBusObjFileDiscriminator') == RESOURCE
            and str(details.get('instructorNumber', {}).get('AttributeMapKeyReferenceType') or '').upper() == 'PARENT'
            and all(attrs.get(name, {}).get('updatable') is True
                    and attrs[name].get('allowChanges') != 'never' for name in NATIVE_PROVIDER_INPUTS)
            and all(not str(a.get('AttributeMapKeyReferenceType') or '').strip()
                    and not templates.metadata.user_key_attribute_names(a) for a in native_references)):
        return 'selected_provider_parent_context'
    return 'unverified'


def check_loader(schema, metadata):
    """A REST child is not proof that the deployed loader registration supports it."""
    issues = []

    def check(condition, message):
        if not condition:
            issues.append(message)

    child = metadata.get('children', {}).get(CHILD, {})
    attrs = {a['name']: a for a in child.get('attributes', [])}
    contract = source_contract(schema, metadata)
    derived = contract == 'loader_derived'
    selected_provider = contract == 'selected_provider_parent_context'
    if derived:
        details = {templates.metadata.normalize_attribute_name(a.get('AttributeName', '')): a
                   for a in schema.attributes.get(CHILD, ())}
        for name in ('providerAccountNumber', 'providerType'):
            reference = str(details.get(name, {}).get('AttributeMapKeyReferenceType') or '').upper()
            check(reference == ('FOREIGN_USER_KEY' if attrs.get(name, {}).get('updatable') is True
                                 else 'FOREIGN_USER_KEY_EXCLUDE'),
                  'Verify source-backed lookup-field payload classification for ' + name)
    rest_inputs = (set(WRITABLE) - {'instructorNumber', 'providerAccountNumber'}
                   | set(DERIVED_REFERENCES)) if derived else set(WRITABLE)
    if selected_provider:
        rest_inputs = set(NATIVE_PROVIDER_INPUTS)
    unsupported = [name for name in sorted(rest_inputs) if attrs.get(name, {}).get('updatable') is not True]
    check(not unsupported, 'Target does not advertise the '
            + ('loader-derived REST inputs' if derived else 'public-number VILT contract') + ' for: '
            + ', '.join(unsupported) + '. Verify the deployed contract; no APEX change was made.')
    if not derived and not selected_provider and (unsupported or any(a.get('inputRequired') is True and a['name'] in DERIVED_REFERENCES
                                         for a in attrs.values())):
        check(False, 'Live loader reference keys are not verified for instructorId and providerAccountId. '
              'An APEX export alone cannot establish deployed derivation or payload behavior.')
    unexpected = [a['name'] for a in child.get('attributes', [])
                  if a.get('inputRequired') is True and a['name'] not in rest_inputs
                  and not (selected_provider and a['name'] == 'instructorId')]
    check(not unexpected, 'Target still requires additional VILT inputs: ' + ', '.join(unexpected)
            + '. Verify server-side public-number resolution before loading.')
    check(schema.discriminator == RESOURCE, 'Wrong loader business object')
    section = schema.sections_by_discriminator.get(CHILD)
    check(section is not None, 'Publish the learningVirtualClassrooms child BO registration before loading VILT')
    source_fields = set(WRITABLE) | {'instructorProviderAccountNumber', 'RestAction'} | ({'providerType'} if derived else set())
    if selected_provider:
        source_fields = rest_inputs | {'instructorNumber', 'instructorProviderAccountNumber', 'RestAction'}
    check(section is None or source_fields <= set(section.attribute_names),
            'VILT loader child lacks required writable attributes or routing key/action')
    check(schema.components.get(CHILD, {}).get('ParentBusObjFileDiscriminator') == RESOURCE,
            'VILT loader child must belong to learningInstructors')
    details = {templates.metadata.normalize_attribute_name(a.get('AttributeName', '')): a
               for a in schema.attributes.get(CHILD, ())}
    parent_key = details.get('instructorNumber', {})
    check('PARENT' in str(parent_key.get('AttributeMapKeyReferenceType') or '').upper(),
            'Verify Data Loader parent routing by instructorNumber before loading')
    association_key = details.get('instructorProviderAccountNumber', {})
    check(templates.metadata.is_key_attribute(association_key)
            or 'instructorProviderAccountNumber' in templates.metadata.user_key_attribute_names(
                details.get('instructorProviderAccountId', {})),
            'Verify Data Loader association routing by instructorProviderAccountNumber before loading')
    check(attrs.get('instructorProviderAccountId', {}).get('hasDefaultValueExpression') is True,
            'Generated VILT identity contract is unavailable')
    actions = {(a.get('name'), a.get('method')) for a in child.get('collection', {}).get('actions', [])}
    item_actions = {(a.get('name'), a.get('method')) for a in child.get('item', {}).get('actions', [])}
    check(('create', 'POST') in actions and ('update', 'PATCH') in item_actions, 'VILT create/update contracts are unavailable')
    require(not issues, 'VILT preflight blocked:\n- ' + '\n- '.join(issues))
    return section
