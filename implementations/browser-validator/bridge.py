"""Non-normative browser transport for the unmodified pinned reference validator."""
import json
import math
from pathlib import Path
from eai_validator import Canon, validate_case

MAX_BYTES = 262_144
MAX_DEPTH = 48
MAX_NODES = 20_000
CANON = Canon(Path('/eai'))


def pairs(items):
    out = {}
    for key, value in items:
        if key in out:
            raise ValueError('Duplicate JSON member name')
        out[key] = value
    return out


def reject_constant(_):
    raise ValueError('Non-finite JSON number')


def parse_case(raw):
    if not isinstance(raw, str) or len(raw.encode('utf-8')) > MAX_BYTES:
        raise ValueError('JSON input exceeds 262144 bytes')
    try:
        value = json.loads(raw, object_pairs_hook=pairs, parse_constant=reject_constant)
    except (RecursionError, UnicodeError) as err:
        raise ValueError('JSON is too deeply nested or invalid') from err
    if not isinstance(value, dict):
        raise ValueError('Expected a JSON object')
    stack = [(value, 1)]
    nodes = 0
    while stack:
        item, depth = stack.pop()
        nodes += 1
        if nodes > MAX_NODES or depth > MAX_DEPTH:
            raise ValueError('JSON exceeds the complexity limit')
        if isinstance(item, dict):
            nodes += len(item)
            if nodes > MAX_NODES:
                raise ValueError('JSON exceeds the complexity limit')
            stack.extend((v, depth + 1) for v in item.values())
        elif isinstance(item, list):
            stack.extend((v, depth + 1) for v in item)
        elif isinstance(item, float) and not math.isfinite(item):
            raise ValueError('Non-finite JSON number')
    return value


def check(raw, profile):
    try:
        if profile not in CANON.profiles:
            raise ValueError('Unknown conformance profile')
        case = parse_case(raw)
    except (ValueError, UnicodeError) as err:
        return json.dumps({'ok': False, 'error': str(err)}, ensure_ascii=False)
    result = validate_case(case, profile, CANON)
    return json.dumps({'ok': True, 'result': result}, ensure_ascii=False, allow_nan=False)
