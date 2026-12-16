# Local validation · 16 December 2026

Windows, Python 3.12.3, Playwright 1.55.0, Edge 159.0.4402.55. See the [evidence register](../evidence/README.md).

|Check|Expected|Observed|
|---|---|---|
|Python suite|10 successful tests|10 passed, 0 failures, 0 skipped|
|Quiz paths|0 and 7 below threshold, 8 and 10 pass|4 of 4 passed with review and retry|
|Browser smoke checks|Keyboard, details, disabled unanswered, duplicate guards, local assets, no console errors|Passed at 375 and 1200 pixel widths for captured states|
|Synthetic dashboard|3 alerts, 2 tickets|Matched. Empty, invalid and HTML-like fields checked|
|Continuous file follower|Wait for input then process three appends|Passed in separate worker|
|Suricata offline|Three single matches and two quiet controls|Skipped. Engine unavailable|
|Live capture|Dedicated authorized interface|Skipped. No designated lab|

Firefox and Kali remain untested targets. Local path verification cannot establish GitHub availability. No external submission or social post is part of the tests.
