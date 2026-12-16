# CodeAlpha | Phishing awareness and network monitoring

Two independent defensive projects for an internship review. The lesson runs directly in a browser. The network lab defaults to synthetic input and never transmits fixtures.

|Project|Path through the system|Local result|
|---|---|---|
|[02 · Pause Point](task_02_phishing_awareness/README.md)|Lesson → guided inspection → ten decisions → review|Four scoring paths checked in Edge|
|[04 · Signal Desk](task_04_network_ids/README.md)|EVE → Python → SQLite tickets → local JSON → read-only dashboard|Kali 2026.3 and Suricata 8.0.8 verified. Five PCAPs passed. Live loopback yielded three alerts and two tickets|

## Quick start on Kali

Use Python 3.11+ and Firefox. Run from the repository root in separate terminals.

```bash
python3 run.py lesson   # http://127.0.0.1:8000
python3 run.py demo     # http://127.0.0.1:8001
python3 run.py test     # standard library only
```

Use Tab and Enter to inspect the notice, complete practice and check missed topics. In the dashboard compare each rule count with the [synthetic snapshot](evidence/task_04/02-synthetic.txt). Stop servers with Ctrl+C. If a port is busy, stop the earlier preview. All previews bind to loopback.

## Reproduce verification

Optional tooling needs internet during setup, Python venv support and Firefox runtime libraries. Tested versions are pinned in [requirements.txt](requirements.txt). Use a compatible system image with browser libraries installed.

```bash
python3 -m venv .venv
source .venv/bin/activate
python run.py setup
python -m playwright install firefox
python run.py verify
```

On Windows the browser script uses installed Edge when available. Verification runs unit tests, synthetic demo, UI tests, link checks and optional offline engine replay. Exit 1 indicates a failure. Exit 2 means incomplete verification even when all available checks pass. Live capture is always a separate manual check. CI runs the standard-library subset only.

|Command|Purpose|
|---|---|
|python run.py evidence|Regenerate browser PNGs from current UI and demo|
|python run.py report|Rebuild A4 PDF and evidence index from the reviewed snapshot|
|python run.py links|Validate relative links, anchors and PDF evidence annotations locally|
|python run.py engine|Validate Suricata configuration and compare five PCAPs to expectations|

Use synthetic data only for public evidence. The lesson keeps answers in memory. The monitor stores local incident data and takes no external action. Review the [lab limits](task_04_network_ids/README.md) before any live use.

## Isolated live check

On a disposable Linux lab with Suricata, iproute2, util-linux and the required namespace and capture privileges, run `bash task_04_network_ids/isolated.sh`. See the [Kali console extract](evidence/task_04/04-kali.txt). The separate lab result is independent of any skips in a local Windows verification run.

## Review materials

[Report](report/CodeAlpha-Cybersecurity-Report.pdf) · [Evidence](evidence/README.md) · [Requirements](docs/requirements.md) · [Test results](docs/test-results.md) · [Sources](docs/references.md)

![Practice results](evidence/task_02/04-results.png)

![Synthetic dashboard](evidence/task_04/01-dashboard.png)
