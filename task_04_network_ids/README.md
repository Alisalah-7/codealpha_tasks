# Signal Desk
Run `python3 run.py demo` from the project root. Open http://127.0.0.1:8001. The sample JSON path is independent of packet replay. No capture permissions are needed for either offline path.

## Engine verification
Tested with Suricata 8.0.8 on Kali with a readable executable on PATH. Check the [manual](../docs/references.md) for your version. Run `python3 run.py engine`. This prints the version, runs -T with project YAML and exclusive local rules, then reads each generated file using -r. The verifier reads each new build/engine/NAME/eve.json directly and compares the full alert ID list, independently of the dashboard. Preserve private logs before repeating. The command clears its previous fixture EVE outputs.

|Fixture|Expected SID (all rev 1)|Scope and possible benign explanation|
|---|---|---|
|dns|1000001 once|signal.example to 198.51.100.53, a test resolver query|
|http|1000002 once|/lab-marker on port 80, a diagnostic request|
|policy|1000003 once|Cleartext HTTP GET on restricted port 8080, possibly a legacy health check|
|ordinary-dns / ordinary-http|none each|news.example and /news on port 80|

Only the documentation subnet 192.0.2.0/24 is monitored by these rules. HTTP destination is 198.51.100.80. A policy match warrants review. It cannot establish malicious intent. The policy covers GET only. Encrypted content and other subnets are outside scope. If validation fails, check version, permissions and parser diagnostics before interpreting counts.

## Reproduce the measured live test

Run `bash task_04_network_ids/isolated.sh` from the repository root in a disposable Kali lab with existing permission for network namespaces, local privileged ports and packet capture. The script requires Bash, iproute2, util-linux, Python and Suricata. It creates a new network namespace, brings up only loopback and assigns three documentation addresses. The Python check refuses the initial network namespace, other interfaces, default routes or nonlocal destinations.

The test runs Suricata in single-threaded libpcap mode on lo and polls EVE during seven intervals. The checksum override is scoped to this loopback process. No system NIC settings are required. The lab uses real local DNS and HTTP exchanges with synthetic content. SIGINT ends capture and the temporary output directory is discarded after comparison. Reported packet counts and timing can vary. Expected alert order is 1000001, 1000002 and 1000003, with two tickets. [Kali results](../evidence/task_04/04-kali.txt) include the loopback offload warning.

## Continuous lab operation
Only after confirming explicit permission, dedicated isolation, the documented lab addressing and existing capture privileges, use three terminals from the repository root. Set LAB_IFACE to the approved interface name yourself. Never use a shared or default network. No service or firewall changes are needed.

```bash
python3 task_04_network_ids/lab.py follow
python3 run.py monitor
python3 task_04_network_ids/lab.py live --authorized-isolated "${LAB_IFACE:?Set an approved isolated interface}"
```

Open http://127.0.0.1:8002. Observe only approved harmless lab activity. Compare timestamps and counts in build/live/eve.json against the individual tickets, including a quiet interval. Stop capture first, let the follower catch up and use Ctrl+C. A waiting status means the input file is absent. The manual capture launcher on a physical interface was not tested.

## Data handling
One writer per folder. Polling reads up to 5,000 complete lines per second. The reader saves file identity, offset and trailing bytes with SQLite updates. It retries partial lines and restarts after rotation or truncation. Drain files before rotation because writes to an already renamed file can be missed. SHA-256 over sorted full JSON suppresses duplicate events across restarts. Different fields remain distinct even within one masked subnet. Byte-equivalent records with identical field values cannot be distinguished.

IPv4 endpoints use /24 and IPv6 /64. Invalid lines increment a counter. Priorities 1 and 2 create timestamped open local tickets with a human review recommendation. Other priorities remain informational. No blocking or messaging occurs. The dashboard refreshes every three seconds and shows ten most recently ingested events, with totals over the entire local database. Small lab use only. Snapshots rewrite full history. Data persists until manual removal. Stop processes and remove private build/live artifacts after authorized review according to lab policy. Never publish raw data.
