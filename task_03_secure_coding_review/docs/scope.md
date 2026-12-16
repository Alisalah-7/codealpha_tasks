# Review scope

A single operator manages a fictional equipment inventory from a local terminal. Python fits the existing repository and provides argument parsing, SQLite and tests without external packages. A small loan register exposes clear state changes and persistence decisions for review.

## Application flow
1. The CLI accepts init, availability, list, checkout and return commands. Example identifiers are EQ-001 and LAB-01. Only seeded equipment and fictional borrower codes are permitted.
2. The domain layer permits available → checked out → available. A checkout assigns a borrower. A return clears it. Duplicate transitions must leave state unchanged.
3. A repository applies conditional updates in a transaction. A list operation reads the inventory without changing it.
4. The terminal displays only relevant synthetic fields and concise outcomes.

## Trust boundaries
- Treat CLI arguments as untrusted. Validate before any write.
- Treat stored records as data. Enforce state constraints and reject inconsistent rows.
- Separate terminal output from optional diagnostics. Avoid exposing local paths or raw input.
- The OS account controls the application directory. Another process under the same account is outside this protection model.

No network access, user accounts, real records, imports or arbitrary database paths are supported. Review the scope again before adding shared access. Tasks 1, 2 and 4 are excluded.
