# Task 3 | Secure coding review

Loan Desk is a single-operator Python CLI for three fictional equipment items. See the [review and remediation record](docs/review.md) and [control checklist](docs/security-checklist.md).

## Run from the repository root

Python 3.11+ with SQLite 3.37+ for STRICT tables. No third-party runtime packages, keys or network access are required.

```bash
python3 run.py task3-demo
python3 run.py task3-test
python3 run.py task3-evidence
```

The demo uses a temporary inventory. Evidence generation uses a separate disposable profile and refreshes only Task 3 transcripts. For persistent synthetic practice under a private OS profile, run the following commands as a standard user.

```bash
python3 run.py task3 init
python3 run.py task3 list
python3 run.py task3 checkout EQ-001 LAB-01
python3 run.py task3 availability
python3 run.py task3 list
python3 run.py task3 return EQ-001
```

Inventory lives in `~/.codealpha-loans/inventory.db`. Initialize once. The application never replaces a previous inventory. Select EQ-001 through EQ-003 and LAB-01 or LAB-02. Return clears the borrower. A repeated checkout leaves the first loan unchanged. Exit codes are 0 for success, 1 for storage errors, 2 for policy or syntax errors and 130 for interruption.

## Data flow

```mermaid
flowchart LR
    A[CLI arguments] --> B[Validate IDs]
    B --> C[Loan policy]
    C --> D[SQLite transaction]
    D --> E[Validated output]
```

Use `availability` to show item status without borrower codes. Both it and `list` open the database read-only. No credentials or real names are accepted. Commands can remain in shell history, so use synthetic IDs only. See [source notes](src/README.md) and [test notes](tests/README.md).

## CodeAlpha M1 requirements
- [x] Select a programming language and application. See the [scope](docs/scope.md).
- [x] Manually review application code against the defensive control checklist.
- [x] Recommend secure coding practices based on the review.
- [x] Document supported findings and remediation steps.

## Additional quality checks
- [x] Map the [defensive controls](docs/security-checklist.md) to code and verify expected behavior.
- [x] Run isolated regression tests and record actual outcomes.
- [x] Prepare a review summary using the [methodology](docs/review-methodology.md), including limitations and any unverified items.

On Windows, run `python task_03_secure_coding_review/check_acl.py` from the project root. The probe creates a temporary inventory and checks both allow lists against the user, SYSTEM and Administrators. It stops on unexpected grants and makes no changes to existing permissions. Results depend on the profile. See [the Windows transcript](../evidence/task_03/04-windows.txt).
