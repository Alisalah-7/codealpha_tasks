"""Pure policies for the synthetic inventory."""
import re

ITEMS = ('EQ-001', 'EQ-002', 'EQ-003')
BORROWERS = ('LAB-01', 'LAB-02')


class PolicyError(ValueError):
    """Only fixed public messages belong here."""


def validate(action, item, borrower):
    if action not in ('checkout', 'return'):
        raise PolicyError('Unknown operation.')
    if not isinstance(item, str) or not re.fullmatch(r'EQ-[0-9]{3}', item) or item not in ITEMS:
        raise PolicyError('Choose EQ-001, EQ-002 or EQ-003.')
    if action == 'checkout':
        if (not isinstance(borrower, str) or not re.fullmatch(r'LAB-[0-9]{2}', borrower)
                or borrower not in BORROWERS):
            raise PolicyError('Choose LAB-01 or LAB-02.')
    elif borrower is not None:
        raise PolicyError('Return accepts only an equipment ID.')


def transition(action, item, borrower, current):
    validate(action, item, borrower)
    if action == 'checkout' and current is not None:
        raise PolicyError('Already checked out.')
    if action == 'return' and current is None:
        raise PolicyError('Already available.')
    return borrower
