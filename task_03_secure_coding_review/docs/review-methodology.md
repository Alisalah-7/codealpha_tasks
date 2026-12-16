# Defensive review method

Applied on 17 December 2026. See the [review record](review.md) for observations, limitations and test outcomes.

1. Record the revision, Python and SQLite versions, reviewed files and excluded components.
2. Manually trace availability, list, checkout and return from the CLI to storage and output. Compare each decision with the control checklist. Manual review is the selected method. Static analysis is optional.
3. Verify expected behavior with temporary databases and synthetic fixtures. Compare inventory before and after each operation. Record commands, outcomes, failures and skips.
4. For each supported observation, record the control ID, source location, expected and observed behavior, impact, recommended change, rationale and regression check. Keep unverified questions separate from findings.
5. After remediation, repeat relevant checks and record the revision and outcome. Leave unresolved items open.

The final summary should separate implemented controls from verified controls, explain exclusions and link only to actual sanitized evidence. The project index assigns E22, E23, E25 and E26 to this review.
