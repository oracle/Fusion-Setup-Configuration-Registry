"""Shared immutable single-load receipt parsing; no task workflow dependencies."""
import re

def receipt(event):
    """Only the documented single-load success report, from the retained connection."""
    if not isinstance(event, dict) or set(event) != {'state', 'markdown'} or event['state'] != 'success':
        raise ValueError('CRS-RECEIPT: successful same-session event required')
    report = event['markdown']
    if not isinstance(report, str) or len(report) > 32768:
        raise ValueError('CRS-RECEIPT: invalid report')
    ids = re.findall(r'^\| Content ID \(Request ID\) \| (UCMFA[0-9]+) \(([1-9][0-9]*)\) \|$', report, re.M)
    names = re.findall(r'^\| Data Set Name \| ([^|\r\n]+) \|$', report, re.M)
    if len(ids) != 1 or len(names) != 1 or report.count('| Content ID (Request ID) |') != 1 or report.count('| Data Set Name |') != 1:
        raise ValueError('CRS-RECEIPT: absent or ambiguous accepted identifiers; reconcile without replay')
    result = {'ContentId': ids[0][0], 'RequestId': ids[0][1], 'dataSetName': names[0]}
    validate_receipt(result)
    return result


def validate_receipt(value):
    if (not isinstance(value, dict) or set(value) != {'ContentId', 'RequestId', 'dataSetName'}
            or not re.fullmatch(r'UCMFA[0-9]+', str(value['ContentId']))
            or not re.fullmatch(r'[1-9][0-9]*', str(value['RequestId']))
            or not isinstance(value['dataSetName'], str) or not value['dataSetName'].endswith('.zip')
            or any(c in value['dataSetName'] for c in ('|', '\r', '\n', '\x00', '/', '\\', '<br>'))
            or '..' in value['dataSetName']):
        raise ValueError('CRS-RECEIPT: invalid accepted load identity')
    return value
