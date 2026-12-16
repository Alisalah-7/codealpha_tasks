# Loan Desk | Defensive control review
17 December 2026 · Python 3.12.3 · SQLite 3.45.1 · Windows

## Scope and method
This assessment covers the Task 3 sources shipped alongside this document, added after repository baseline 5624ee6. The operator uses three fictional items and two borrower codes. The review followed [the method](review-methodology.md) and compared each command with the [control objectives](security-checklist.md). No external application, production data or third-party system was involved.

|Trace|Observed implementation|Verification|
|---|---|---|
|CLI → policy|[Parser.error and main](../app.py) return fixed messages. [validate](../src/domain.py) checks both shape and membership before storage access.|test_bad_ids, test_output_privacy, test_policy|
|List → display|[inventory](../src/storage.py) opens a read-only SQLite connection. checked_rows requires the complete inventory before printing.|test_read_only, test_list_without_init, test_partial_inventory|
|Checkout / return → commit|[change](../src/storage.py) reserves the write transaction before reading. Bound parameters and a prior-state condition protect the transition. A postcondition compares all rows before commit.|test_competing_checkouts, test_duplicate, test_rollback, test_round_trip|
|Initialization → storage|[initialize](../src/storage.py) prepares a complete draft and publishes without replacement.|test_init_once, test_init_retry, test_storage_errors|

## Observed reliability issue and remediation
**R01 · C06 and C12 · Corrected locally.** The first implementation created the final database file before setting up the schema. A controlled initialization failure left that file in place. The retry test expected exit 0 but received 1. This prevented normal recovery even though there was no valid inventory. The initial run had 17 passes and one failure. No loss of an existing inventory was observed.

The revised implementation creates a private temporary directory on the same filesystem, commits and validates the seed rows, closes the connection and publishes the file without replacing an existing inventory. Windows uses rename and POSIX uses a hard link followed by removal of the draft name. The final [test transcript](../../evidence/task_03/02-tests.txt) records a successful retry. Keep both retry and no-overwrite tests when changing storage.

## Recommendations and limits
- **Before deployment:** verify private OS profile permissions. Windows inherits directory ACLs. Independent ACL validation and the POSIX ownership and mode checks were not exercised on this host. The application assumes a trusted home directory. It does not protect against processes running as the same account.
- **Before sharing:** retain the single-operator boundary. Borrower codes identify sample records only. Introducing multiple operators would require explicit identity, permissions and audit design.
- **On storage failure:** preserve the original file. Check the directory, ownership and storage availability before retrying. Do not automatically replace an existing database. No crash or power-loss recovery guarantee was tested.
- **For maintenance:** keep Python and SQLite supported, rerun both transaction and privacy checks after updates, and avoid collecting user input in diagnostics.

## Evidence and conclusion
The [nine-command workflow](../../evidence/task_03/01-workflow.txt) shows one accepted loan, a rejected second checkout, the original assignment retained, a return and rejection of a duplicate return. The final 18 tests passed. This is a focused implementation and verification of defensive controls, not an independent vulnerability assessment or certification.
