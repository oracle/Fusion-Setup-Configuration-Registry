"""Read Core's JSON response when OAuth progress precedes it on stdout.

Do not print or persist the discarded authentication diagnostics. Core retains
all responsibility for transport, origin binding, authentication and retries.
"""
import json


def parse_core_json(output):
    try:
        return json.loads(output)
    except ValueError:
        # --raw emits the response as the final JSON document. Only accept a
        # complete trailing document; never extract a fragment from an error.
        lines = output.splitlines(keepends=True)
        for index, line in enumerate(lines):
            if not line.lstrip().startswith(('{', '[')):
                continue
            try:
                return json.loads(''.join(lines[index:]))
            except ValueError:
                # The first JSON-looking line must begin the whole response;
                # never skip an earlier document/error to accept a later one.
                raise ValueError('Core response contains ambiguous or incomplete JSON') from None
        raise ValueError('Core response does not end with a JSON document') from None
