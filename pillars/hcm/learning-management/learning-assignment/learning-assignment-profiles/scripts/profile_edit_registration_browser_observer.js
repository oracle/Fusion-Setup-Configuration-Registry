/** Read-only APEX observer for the workflow-selected browser host.
 * Pass an already authenticated CUA tab; never use direct application APIs.
 * The selectors below were qualified against the visible registration form.
 * This module does not save, generate, publish, log in, or submit loads.
 */
async function observeRegistration(tab, context, selections) {
  const url = new URL(await tab.url());
  if (!context.registrationSourceOrigin ||
      !context.registrationSourceOrigin.startsWith('https://') ||
      url.origin !== context.registrationSourceOrigin ||
      !url.pathname.endsWith('/configure-adf-boss-business-object'))
    throw new Error('REGISTRATION_PAGE_REQUIRED');
  const registrationId = url.searchParams.get('p21_business_object_id');
  if (!/^\d+$/.test(registrationId || '')) throw new Error('REGISTRATION_ID_REQUIRED');
  const observedAt = new Date().toISOString();
  const components = {};
  let tree;
  for (const selection of selections) {
    if (!/^\d+$/.test(selection.id) || !/^[A-Za-z][A-Za-z0-9_]*$/.test(selection.resource))
      throw new Error('REGISTRATION_SELECTION_INVALID');
    await tab.playwright.locator('#p21Tree').getByText(selection.label, {exact:true}).click();
    await tab.playwright.domSnapshot();
    await tab.playwright.locator('[data-field="resourceName"][value="' + selection.resource + '"]')
      .waitFor({state:'attached', timeoutMs:15000});
    let result;
    // Tree selection and details load independently. Never read the old form.
    for (let attempt = 0; attempt < 10; attempt++) {
      result = await tab.playwright.evaluate(expected => {
        const one = selector => {
          const matches = document.querySelectorAll(selector);
          if (matches.length !== 1) throw new Error('REGISTRATION_CONTROL_REQUIRED');
          return matches[0];
        };
        const field = name => one('[data-field="' + name + '"]');
        const selected = one('#p21Tree .p21-tree-row.selected');
        if (selected.getAttribute('data-node-id') !== expected.id ||
            field('resourceName').value !== expected.resource) return null;
        const flags = {};
        for (const [name, region] of Object.entries({mandatoryOnCreateFlag:'p21Mandatory',
          excludeInPayloadFlag:'p21ExcludePayload',excludeFlag:'p21ExcludeDat',
          extendedStringFlag:'p21Extended',arrayAttributeFlag:'p21ArrayAttributes'})) {
          const panel = one('#' + region);
          const inputs = [...panel.querySelectorAll('[data-attr-flag="' + name + '"]')];
          if (!inputs.length) throw new Error('REGISTRATION_FLAGS_REQUIRED');
          flags[name] = inputs.filter(e=>e.checked).map(e=>e.getAttribute('data-attr-name')).sort();
        }
        const tree = [...one('#p21Tree').querySelectorAll('.p21-tree-row')].map(row => {
          const parent = row.parentElement.parentElement.closest('li');
          return {id:row.getAttribute('data-node-id'),
            parent_id:parent ? parent.querySelector('.p21-tree-row').getAttribute('data-node-id') : null,
            excluded:row.querySelector('input.exclude').checked};
        });
        const userKeys = one('#p21UserKeys');
        const queries = [...userKeys.querySelectorAll('textarea[data-uk-query]')].map(e=>e.value);
        if (queries.length !== 1) throw new Error('REGISTRATION_USER_KEY_SETS_UNSUPPORTED');
        const row = {source_component_id:expected.id,resource_name:field('resourceName').value,
          top_discriminator:field('topDiscriminator').value,
          surrogate:[...one('#p21Surrogate').querySelectorAll('[data-surrogate-choice]:checked')]
            .map(e=>e.getAttribute('data-surrogate-choice')),
          selected_user_keys:[...userKeys.querySelectorAll('[data-uk-attr]:checked')]
            .map(e=>e.getAttribute('data-uk-attr')), queries,
          table_name:field('tableName').value,surrogate_column:field('surrogateIdColumnName').value,
          post_url:field('postUrl').value,patch_url:field('patchUrl').value,
          group_by:field('groupByExpression').value,order_by:field('orderByExpression').value,
          effective_dated:field('isEffectiveDateResource').checked,
          eff_resource:field('isEffResource').checked,key_flex:field('isKeyFlex').checked,
          foreign_key_sets_present:one('#p21ForeignKeyBody').children.length > 0,
          custom_headers_present:one('#p21HeaderBody').children.length > 0,
          excluded_actions_present:one('#p21ExcludedActions .p21-selected').textContent.trim() !== 'No actions excluded.',
          flags};
        return {tree,row};
      }, selection);
      if (result) break;
      await tab.playwright.domSnapshot();
    }
    if (!result) throw new Error('REGISTRATION_FORM_NOT_READY');
    if (tree && JSON.stringify(tree) !== JSON.stringify(result.tree))
      throw new Error('REGISTRATION_TREE_CHANGED');
    tree = result.tree;
    components[selection.resource] = result.row;
  }
  return {source_origin:url.origin,registration_id:registrationId,
    origin:context.origin,environment:context.environment,observed_at:observedAt,tree,components};
}
if (typeof module !== 'undefined') module.exports = {observeRegistration};
