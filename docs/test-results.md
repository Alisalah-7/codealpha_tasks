# Local validation · 16–17 December 2026

Windows, Python 3.12.3, Playwright 1.55.0, Edge 159.0.4402.55. See the [evidence register](../evidence/README.md).

|Check|Expected|Observed|
|---|---|---|
|Task 1 Python|16 tests with fixed expectations|16 passed, 0 failures, 0 skipped|
|Task 1 browser|10 rows, 484 bytes, HTTP subset 163 bytes|Matched, including CSV and JSON downloads. Keyboard, error recovery, local receipt and mobile rendering passed|
|Task 3 Python|19 isolated policy and storage tests|19 passed after initialization retry correction, 0 failures, 0 skipped|
|Task 4 Python|10 successful tests|10 passed, 0 failures, 0 skipped|
|Quiz paths|0 and 7 below threshold, 8 and 10 pass|4 of 4 passed with review and retry|
|Browser smoke checks|Keyboard, details, disabled unanswered, duplicate guards, local assets, no console errors|Passed at 375 and 1200 pixel widths for captured states|
|Synthetic dashboard|3 alerts, 2 tickets|Matched. Empty, invalid and HTML-like fields checked|
|Continuous file follower|Wait for input then process three appends|Passed in separate worker|
|Suricata offline|Three single matches and two quiet controls|Passed on Kali. Three exact matches and two quiet controls|
|Live capture|Dedicated authorized interface|Passed on Kali. Isolated loopback, 32 packets, zero drops, three alerts and two tickets|

## Packet analysis

The local UDP demo delivered 19 application bytes between two connected loopback sockets. Those bytes are excluded from IPv4 fixture counts. A separate [Kali interface test](../evidence/task_01/13-kali.txt) captured one 47-byte IPv4 UDP packet inside a new loopback-only namespace. All 16 tests also passed as UID 65534. The initial UI run reported a favicon policy error. After correcting the image policy, the browser suite passed. See the [Python transcript](../evidence/task_01/11-tests.txt).

## Loan Desk · 17 December 2026

[Workflow](../evidence/task_03/01-workflow.txt) and [tests](../evidence/task_03/02-tests.txt) cover ten CLI outcomes and 19 tests on Windows. [Kali](../evidence/task_03/03-kali.txt) passed the same suite including POSIX mode enforcement. The [Windows ACL probe](../evidence/task_03/04-windows.txt) passed on an ordinary temporary profile and rejected an additional sandbox grant. See the [review](../task_03_secure_coding_review/docs/review.md).

## Kali lab follow-up

The first Windows run skipped engine and capture checks. A separate disposable Kali GNU/Linux 2026.3 cloud guest ran Suricata 8.0.8 on 16–17 December 2026. After package setup, both experiments ran in private network namespaces. See the [selected console output](../evidence/task_04/04-kali.txt).

- Configuration validation loaded all three rules with zero failures or skips. Each PCAP produced exactly the expected ID list.
- The live test created actual local sockets inside an isolated network namespace. It observed a quiet interval, ordinary DNS and HTTP, the DNS indicator, the marked HTTP request, a restricted-port GET and a final quiet interval. Only the three designated events generated alerts.
- Suricata reported 28.940 seconds on the first run and 21.581 seconds on the repeat. Both runs processed 32 packets with zero drops, three alerts and two tickets. The repeat used a virtual network adapter for package installation only. The engine and live tests ran in separate isolated namespaces. The EVE reader counted zero invalid lines. Direct EVE comparison agreed with the reader. Two qualifying alerts created local tickets.
- The loopback driver rejected offload changes. The test used the local checksum override and does not establish hardware checksum behavior, throughput, long-term stability or visibility on a physical network. The dashboard screenshot remains a synthetic JSON demonstration.

Both UI suites also passed in [Firefox 141 on Windows](../evidence/task_02/06-firefox.txt). Local path verification cannot establish GitHub availability. No external submission or social post is part of the tests.
