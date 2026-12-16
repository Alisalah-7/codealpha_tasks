# Regression checks

Use unittest and temporary SQLite databases. Cover valid checkout and return, rejected identifiers, unknown inventory, duplicate operations, unchanged state on failure, output privacy and read-only listing. Run `python3 run.py task3-test` from the repository root. [The suite](test_loans.py) also verifies initialization retry, one winner for competing checkouts and rollback after a simulated post-write failure.
