# Packet Desk · Basic Network Sniffer
Controlled laboratory packet analysis edition · Task 1

Explore a packet one layer at a time. Compare the direction of a request and its reply, account for every byte, and distinguish packet data from the message delivered to a UDP application.

![Packet Desk overview](../evidence/task_01/02-overview.png)

## Run locally
Use Python 3.11+ from the repository root. The offline mode needs no packages, network access or administrator privileges. The [runtime requirements](requirements.txt) file documents this. Browser automation uses the optional [root setup](../README.md).

```bash
python3 run.py task1-setup
python3 run.py task1-fixtures
python3 run.py task1-demo
python3 run.py task1-demo --label HTTP
python3 run.py task1-loopback
python3 run.py task1-dashboard
```

Open the printed 127.0.0.1 URL. Port 0 requests an available port from the OS. Stop the server with Ctrl+C. To choose a fixed port, copy [default.json](config/default.json) to build/local.json after the first demo, edit it and pass `--config build/local.json`. Use port 0 or 8003–65535 and a preview limit of 1–120 characters. A busy fixed port requires a different port or 0.

## Guided exercise
1. Select **Analyze samples**. Compare 10 packets, 484 IPv4 bytes and a 48.4-byte mean with the protocol counts. Time labels are seconds within 12:00 UTC on 1 January 2026. The clock is synthetic.
2. Select HTTP at 12:00:05 using Tab and Enter. Of its 83 bytes, IPv4 accounts for 20, TCP for 20 and the request for 43. The next record reverses source and destination. This is a teaching pair, not a reconstructed TCP session.
3. Filter by HTTP. The chart and exports now cover two packets totaling 163 bytes. Download CSV or JSON. Clear removes the displayed results. Reset restores the full sample. Neither action deletes previous downloads.
4. Select **Send local message**. Two connected UDP sockets bound to 127.0.0.1 exchange a fixed 19-byte message with a two-second timeout. Only the expected peer and content are accepted. The receipt has ephemeral ports and stays outside offline totals.

![Example HTTP breakdown](../evidence/task_01/05-details.png)

## Architecture and files

```mermaid
flowchart LR
  G[Fixture generator] --> P[IPv4 parser]
  P --> R[Structured records]
  R --> F[Label filter]
  F --> S[Statistics and charts]
  F --> E[JSON or CSV]
  T[Local UDP sender] --> U[Connected receiver]
  U --> A[Separate receipt]
  L[Isolated Linux loopback] --> C[One IPv4 packet]
  C --> P
  P --> V[Compare with UDP delivery]
```

|Path|Role|
|---|---|
|fixtures/generate.py|Constructs fixed binary IPv4 datagrams with standard-library struct and ipaddress|
|src/parse.py|Validates header boundaries, normalizes timestamps and produces printable previews|
|src/stats.py and src/storage.py|Filter, count, validate settings and serialize results|
|isolated.py|Separate Linux capture and delivery comparison|
|src/loop.py|Application-owned UDP sockets|
|app.py and config/|CLI, settings and local HTTP server with explicit routes|
|dashboard/|Offline HTML, CSS and JavaScript|
|tests/ and capture.py|Unit tests, local integration, browser checks and evidence generation|

The dashboard and CLI regenerate the same samples in memory. The fixtures command saves a readable timestamp and hex snapshot for study. Batch commands replace records.json and records.csv in build/task01 with the selected records. Activity logging records actions and request methods there without payloads. Browser downloads use the browser's download location.

## Reading the protocols

|Label|Count|Meaning|
|---|---:|---|
|TCP|3|Transport segments with ports and a data offset|
|UDP|2|Datagrams with ports and a declared length|
|ICMP|2|Echo request and reply, with no transport ports|
|DNS|1|A fixed lab.example address query carried by UDP|
|HTTP|2|Request and response start lines carried by TCP|

Each packet gets one display label. The transport field preserves the underlying layer, so counting by transport instead gives 5 TCP, 3 UDP and 2 ICMP. Length includes the IPv4 header and excludes link-layer framing. Previews are abbreviated interpretations. The dashboard uses only generated samples.

## Validation
Run `python3 run.py task1-test` for the standard-library suite. After browser setup, run `python3 run.py task1-ui` for checks only or `python3 run.py task1-evidence` to refresh the captures. Run `python3 run.py report` after reviewing the results and updating the manifest in publish.py as needed.

The recorded run passed 16 Python tests with zero failures or skips. Tests use independently specified lengths, timestamps, ports, labels and totals. The Edge browser run checked keyboard operation, statistics against rows, filtered downloads, error recovery, UDP, clear/reset and a 390-pixel viewport. The error screenshot uses an intentionally invalid local response. See [E10–E21](../evidence/README.md) and [test results](../docs/test-results.md).

## Scope and privacy

Offline parsing covers generated, unfragmented IPv4 datagrams with 20-byte IPv4 headers. The parser checks lengths but does not validate checksums, reassemble streams or implement general application decoders. Keep the server local and stop it after use. The UDP button verifies application delivery only.

## Isolated live packet capture

Run `python3 run.py task1-isolated` from the project root in a disposable Linux lab with Python 3.12+, iproute2 at /usr/sbin/ip and privileges for network namespace creation, link setup and packet sockets. No interface or payload arguments are accepted. The [program](isolated.py) creates a fresh namespace, requires only lo and binds its IPv4 packet socket to that interface. It sends one fixed local datagram, reads one packet with a two-second timeout and compares the decoded addresses, ports, length and content with the connected sockets. Failure stops the run. The process exits without saving raw packets.

[Kali console output](../evidence/task_01/13-kali.txt) shows 20 IPv4 header bytes + 8 UDP header bytes + 19 message bytes = 47 bytes. The port numbers and timestamp vary. This result is independent of the ten offline samples and Task 4.

Potential extensions include synthetic IPv6 examples and checksum exercises. See [Python sockets, RFC 791 and RFC 768](../docs/references.md).
