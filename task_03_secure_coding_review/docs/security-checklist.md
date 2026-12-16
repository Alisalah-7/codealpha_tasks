# Defensive control checklist

17 December 2026. Test names refer to [the regression suite](../tests/test_loans.py). See [review limits](review.md). Exclusions apply only to the single-user scope.

|ID and objective|Recommended implementation|Expected behavior|Verification criterion|Status|
|---|---|---|---|---|
|C01 Validate input|Allow known commands and full ASCII ID patterns EQ-[0-9]{3} and LAB-[0-9]{2}. Check seeded membership.|Reject malformed or unknown IDs before writing.|Compare state before and after missing, oversized, malformed and unknown IDs.|Passed: bad_ids, output_privacy|
|C02 Minimize data|Store equipment IDs, availability and synthetic borrower codes only. Clear the borrower on return.|Available items have no borrower.|Inspect schema and returned rows for unnecessary fields or retained codes.|Passed: round_trip and schema review|
|C03 Authentication|Delegate identity to the local OS account. Provide no application login.|Only a local operator is assumed.|Confirm the design has no remote or shared account entry point before release.|Application login out of scope|
|C04 Authorization|Restrict data access to the operator and enforce allowed actions in the domain layer.|Listing cannot write. Invalid transitions cannot change ownership.|Check directory permissions and compare rows after repeated checkout and return.|Transitions passed: duplicate, competing_checkouts. E25 POSIX and E26 Windows profile checks|
|C05 Password protection|Do not request, store or log passwords. Reassess before introducing accounts.|No password lifecycle exists.|Confirm absence of password options, fields and prompts.|Not applicable|
|C06 Database integrity|Bind values with SQLite placeholders. Apply constraints and conditional updates inside transactions.|Exactly one valid transition commits. Errors roll back.|Review SQL bindings and verify unchanged rows after a failed transaction.|Passed: rollback, constraints, init_retry|
|C07 Exception handling|Catch expected validation and storage errors at the CLI boundary.|Return a nonzero status and concise guidance without tracebacks.|Check exit codes and stderr for invalid input and unavailable storage.|Passed: storage_errors, interrupt|
|C08 Logging privacy|Keep diagnostics off by default. If enabled, record operation and outcome only.|No raw arguments, borrower details or database paths appear in diagnostics.|Inspect captured output using distinctive synthetic markers.|No logger. Passed: output_privacy, rollback, availability_privacy|
|C09 Secret management|Require no keys, tokens or credentials. Keep local files outside source control.|Startup requires no private settings.|Review tracked configuration and verify startup in a clean environment.|Reviewed: no secrets required|
|C10 Dependencies|Use maintained Python 3.11+ with standard-library modules only.|No downloads during normal operation.|Review imports and run offline in a clean environment with SQLite support.|Standard library only. Windows run passed|
|C11 Least privilege|Run without elevation in an operator-only application directory.|No system writes or network listeners.|Verify normal operation as a standard user and inspect file permissions.|Passed under UID 65534. Windows standard temporary profile passed. Sandbox grants differ, see review.|
|C12 Secure configuration|Use a fixed application database name and reject unsafe storage locations. Do not fall back to shared directories.|Invalid storage configuration stops writes.|Check behavior with an unavailable directory and confirm no fallback database.|Passed: wrong_file_type and init_once. POSIX private_storage rejected group-readable file and shared directory|
|C13 Regression testing|Isolate unittest cases with fresh fixtures and temporary storage.|Tests are repeatable and leave operator data untouched.|Run twice, compare outcomes and verify cleanup.|Passed: repeated isolated runs|

## Design references
- [OWASP Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html) for syntactic and semantic checks.
- [Python sqlite3 documentation](https://docs.python.org/3/library/sqlite3.html) for parameter binding and transaction handling.
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) for event selection and data exclusions.
