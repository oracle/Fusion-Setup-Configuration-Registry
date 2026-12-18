"""Native unused-delete metric, scoped to the exact canonical CAP root."""
import re
import cap_read
import cap_lifecycle_policy as policy
from cap_profile_inspection import child_names


def observe(fetch, root, *, parent_path, baseline, observed_at):
    policy.require('metrics' in child_names(root), 'CAP metrics child is not advertised', 'catalog mismatch')
    desc = cap_read.resource_description(fetch(parent_path + '/child/metrics/describe', {}), 'metrics')
    attrs = desc.get('attributes', [])
    fields = [a for a in attrs if isinstance(a, dict) and a.get('name') == 'whereUsedCount']
    policy.require(len(fields) == 1 and fields[0].get('type') in {'integer', 'number', 'string'}
                   and fields[0].get('updatable') is False, 'Read-only CAP usage metric unavailable', 'catalog mismatch')
    item = fetch(parent_path, {'expand': 'metrics', 'onlyData': 'false'})
    policy.require(isinstance(item, dict) and all(k in item and
        (str(item[k]) == v if k == 'learningCatalogProfileId' and type(item[k]) in (int, str) else item[k] == v)
        for k, v in baseline.items()), 'CAP baseline changed during usage inspection')
    page = item.get('metrics')
    policy.require(isinstance(page, dict) and isinstance(page.get('items'), list)
        and len(page['items']) == 1 and type(page.get('count')) is int and page['count'] == 1
        and type(page.get('offset')) is int and page['offset'] == 0 and page.get('hasMore') is False,
        'CAP usage requires one complete metric row', 'catalog mismatch')
    row = page['items'][0]
    value = row.get('whereUsedCount') if isinstance(row, dict) else None
    policy.require(type(value) in (int, str) and re.fullmatch(r'0|[1-9][0-9]{0,8}', str(value)),
                   'CAP usage count is missing or invalid', 'catalog mismatch')
    return {'complete': True, 'where_used_count': int(value), 'baseline_sha256': policy.digest(baseline),
            'observed_at': observed_at, 'metadata_sha256': policy.digest(desc), 'response_sha256': policy.digest(page),
            'scope': 'Native current active learning-content contributor relations; not tenant-global absence'}
