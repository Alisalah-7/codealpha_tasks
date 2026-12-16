import csv
import io
import json
from pathlib import Path

FIELDS = 'utc source destination sport dport transport protocol length ip_header next_header payload preview'.split()


def config(path):
    data = json.loads(Path(path).read_text(encoding='utf8'))
    if not isinstance(data, dict) or set(data) != {'port', 'preview'} or any(type(x) is not int for x in data.values()):
        raise ValueError('Expected integer port and preview')
    if not (data['port'] == 0 or 8003 <= data['port'] <= 65535) or not 1 <= data['preview'] <= 120:
        raise ValueError('Use port 0 or 8003–65535 and preview 1–120')
    return data


def export(rows, fmt):
    if fmt == 'json':
        return json.dumps(rows, indent=2)
    if fmt != 'csv':
        raise ValueError('Use json or csv')
    out = io.StringIO(newline='')
    writer = csv.DictWriter(out, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()
