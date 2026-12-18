"""Exact, host-generated business confirmation; never a saved Core approval."""
import json
import base64


def transport_chunks(text):
    """Short ASCII frames survive Windows console wrapping without changing text."""
    value=base64.b64encode(text.encode('utf-8')).decode('ascii')
    return [value[i:i+32] for i in range(0,len(value),32)]


def activity_changes(rows):
    """Show exact deltas and their schedule context without REST transport metadata."""
    result=[]
    from event_activity_policies import FIELDS
    schedule={'title','activityType','startDate','endDate','timezone','classrooms','instructors'}|set(FIELDS)
    for row in rows:
        before,after=row.get('before'),row.get('after')
        item={k:v for k,v in row.items() if k not in ('before','after')}
        if row['action']=='update':
            changed={k for k in set(before)|set(after) if before.get(k)!=after.get(k)}
            keys=schedule|changed
            item.update(before={k:v for k,v in before.items() if k in keys and (v is not None or k in changed)},
                        after={k:v for k,v in after.items() if k in keys and (v is not None or k in changed)})
        else:
            item.update(before={k:v for k,v in (before or {}).items() if k in schedule} if before else None,
                        after=after)
        result.append(item)
    return result


def question(core_markdown, summary):
    if not isinstance(core_markdown,str) or not core_markdown.strip() or not isinstance(summary,dict) or not summary:
        raise ValueError('EVT-CONFIRMATION: current Core preview and business values required')
    return core_markdown+'\n\nExact action and business values for this approval:\n\n```json\n'+json.dumps(summary,ensure_ascii=False,indent=2,sort_keys=True)+'\n```'


def require_presented(expected, presented):
    if not isinstance(presented,str) or presented!=expected:
        raise ValueError('EVT-CONFIRMATION: displayed approval differs from captured business values; correct the proposal and obtain exact approval')
