"""Loan Desk command line. Validation messages never echo arguments."""
import argparse
from pathlib import Path
import sqlite3
import sys
import tempfile

from src import storage
from src.domain import PolicyError


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise PolicyError('Invalid command. Use --help for syntax.')


def parser():
    cli = Parser(prog='loan-desk', allow_abbrev=False, description='Synthetic equipment loans')
    commands = cli.add_subparsers(dest='action', required=True)
    for name in ('init', 'list', 'availability', 'demo'):
        commands.add_parser(name)
    checkout = commands.add_parser('checkout')
    checkout.add_argument('item')
    checkout.add_argument('borrower')
    commands.add_parser('return').add_argument('item')
    return cli


def display(home, *, availability=False):
    for item, borrower in storage.inventory(home).items():
        status = 'On loan' if availability and borrower else borrower
        print(item, status or 'Available', sep='  |  ')


def demo():
    with tempfile.TemporaryDirectory() as folder:
        print('LOAN DESK  /  isolated synthetic demonstration')
        storage.initialize(folder)
        display(folder)
        print('Checkout EQ-001 to LAB-01')
        storage.change(folder, 'checkout', 'EQ-001', 'LAB-01')
        try:
            storage.change(folder, 'checkout', 'EQ-001', 'LAB-02')
        except PolicyError as err:
            print('Duplicate rejected:', err)
        else:
            raise RuntimeError('Duplicate was accepted')
        display(folder)
        print('Return EQ-001')
        storage.change(folder, 'return', 'EQ-001')
        display(folder)


def main(argv=None, home=None):
    try:
        args = parser().parse_args(argv)
        if args.action == 'demo':
            demo()
        else:
            if home is None:
                home = Path.home()
            if args.action == 'init':
                storage.initialize(home)
                print('Inventory initialized.')
            elif args.action in ('list', 'availability'):
                display(home, availability=args.action == 'availability')
            else:
                storage.change(home, args.action, args.item, getattr(args, 'borrower', None))
                print('Inventory updated.')
        return 0
    except PolicyError as err:
        print(err, file=sys.stderr)
        return 2
    except FileExistsError:
        print('Storage already exists. No overwrite performed.', file=sys.stderr)
    except (sqlite3.Error, OSError, RuntimeError):
        print('Storage unavailable. Check initialization and private access.', file=sys.stderr)
    except KeyboardInterrupt:
        print('Interrupted.', file=sys.stderr)
        return 130
    return 1


if __name__ == '__main__':
    sys.exit(main())
