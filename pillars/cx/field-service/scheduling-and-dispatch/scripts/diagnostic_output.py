"""Single-record diagnostic output for Field Service setup runners."""
import json
import sys
import unicodedata


def diagnostic_text(value: object) -> str:
    """Escape terminal controls and Unicode line/direction controls, not data."""
    return ''.join(
        json.dumps(char, ensure_ascii=True)[1:-1]
        if unicodedata.category(char) in {'Cc', 'Cf', 'Zl', 'Zp'} else char
        for char in str(value)
    )


def emit_workflow_error(message: object, *, task_code: str, result: dict | None = None,
                        failure_class: str = 'input_validation') -> None:
    """Keep partial progress and diagnostics in one physical JSON stderr line."""
    record = dict(result) if result is not None else {
        'status': 'blocked', 'failureClass': failure_class,
    }
    record.setdefault('taskCode', task_code)
    record['message'] = diagnostic_text(message)
    print(json.dumps(record, ensure_ascii=True, sort_keys=True), file=sys.stderr)
