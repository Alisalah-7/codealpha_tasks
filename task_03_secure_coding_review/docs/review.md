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

## S01 · C04 and C08 · Minimize data in status views

**Observation.** At baseline e21d2f6 the only inventory view printed the synthetic borrower code for every checked-out item. That detail helps the operator reconcile a loan, but an availability check only needs the item and its status. Copying a full listing into a status update would share unnecessary identifiers. No real records or unauthorized access were observed.

**Change.** In [display and main](../app.py), the new read-only `availability` command prints Available or On loan. Use this view for status summaries and reserve `list` for the operator. Both use the same validated inventory. This is output minimization, not access control.

**Verification.** Compare the consecutive list and availability outputs in [E22](../../evidence/task_03/01-workflow.txt). The same loan remains active and only the detailed view shows LAB-01. The regression test `test_availability_privacy` also requires empty stderr and two available items.

## Observed reliability issue and remediation
**R01 · C06 and C12 · Corrected locally.** The first implementation created the final database file before setting up the schema. A controlled initialization failure left that file in place. The retry test expected exit 0 but received 1. This prevented normal recovery even though there was no valid inventory. The initial run had 17 passes and one failure. No loss of an existing inventory was observed.

The revised implementation creates a private temporary directory on the same filesystem, commits and validates the seed rows, closes the connection and publishes the file without replacing an existing inventory. Windows uses rename and POSIX uses a hard link followed by removal of the draft name. The final [test transcript](../../evidence/task_03/02-tests.txt) records a successful retry. Keep both retry and no-overwrite tests when changing storage.

## Recommendations and limits
- **Before deployment:** verify private OS profile permissions. Windows inherits directory ACLs. [E26](../../evidence/task_03/04-windows.txt) records a separate Windows ACL inspection of a disposable inventory. The standard temporary profile passed. The execution sandbox had an additional grant and failed the same allowlist check. Recheck the target profile before use. The probe inspects allow entries and does not calculate effective rights. The application assumes a trusted home directory. It does not protect against processes running as the same account.
- **Before sharing:** retain the single-operator boundary. Borrower codes identify sample records only. Introducing multiple operators would require explicit identity, permissions and audit design.
- **On storage failure:** preserve the original file. Check the directory, ownership and storage availability before retrying. Do not automatically replace an existing database. No crash or power-loss recovery guarantee was tested.
- **For maintenance:** keep Python and SQLite supported, rerun both transaction and privacy checks after updates, and avoid collecting user input in diagnostics.

## Platform verification · C04, C11 and C12

[Kali under UID 65534](../../evidence/task_03/03-kali.txt) passed all 19 tests. The private storage test checked file and directory ownership, refused a group-readable database (0640), read it again at 0600 and refused a shared directory (0755). Windows uses inherited access rules, so check the intended profile independently with [check_acl.py](../check_acl.py).

## Evidence and conclusion
The [ten-command workflow](../../evidence/task_03/01-workflow.txt) shows one accepted loan, a rejected second checkout, the original assignment retained, a return and rejection of a duplicate return. The final 19 tests passed. This is a focused implementation and verification of defensive controls, not an independent vulnerability assessment or certification.
