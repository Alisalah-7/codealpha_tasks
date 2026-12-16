from collections import Counter

LABELS = ('TCP', 'UDP', 'ICMP', 'DNS', 'HTTP')


def select(rows, label):
    if label not in ('All', *LABELS):
        raise ValueError('Unknown protocol filter')
    return [r for r in rows if label == 'All' or r['protocol'] == label]


def summarize(rows):
    total = sum(r['length'] for r in rows)
    return dict(count=len(rows), bytes=total, mean=total / len(rows) if rows else 0,
                distribution=dict(Counter(r['protocol'] for r in rows)))
