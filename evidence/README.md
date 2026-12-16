# Evidence register

16–17 December 2026, Baku time. E22–E23 use python run.py task3-evidence. E24–E25 contain selected Kali console lines. E26 covers a standard temporary profile. E27 uses CODEALPHA_BROWSER=firefox. Task 1 uses python run.py task1-evidence. Tasks 2 and 4 use python run.py evidence for PNGs. TXT files contain terminal output. E09 contains selected guest console lines. Test traffic was synthetic.

|ID|Task|Requirement|Source or state|Observed caption|File|
|---|---|---|---|---|---|
|E01|02|Recognition|Opening lesson|Sender and site guidance visible|[01-lesson.png](task_02/01-lesson.png)|
|E02|02|Interaction|Destination selected|Explanation shown on mobile|[02-signs.png](task_02/02-signs.png)|
|E03|02|Feedback|Question nine|Incorrect answer explained|[03-review.png](task_02/03-review.png)|
|E04|02|Scoring|Practice summary|8/10 passed with two review topics|[04-results.png](task_02/04-results.png)|
|E05|02|Responsive layout|375 px lesson|No horizontal overflow|[05-mobile.png](task_02/05-mobile.png)|
|E06|04|Visualization|Synthetic dashboard|3 alerts and 2 open tickets|[01-dashboard.png](task_04/01-dashboard.png)|
|E07|04|Local response|python task_04_network_ids/lab.py demo|Masked events and timestamped tickets|[02-synthetic.txt](task_04/02-synthetic.txt)|
|E08|04|Pipeline|python run.py test|10 passed including continuous input|[03-tests.txt](task_04/03-tests.txt)|
|E09|04|Kali validation|python3 run.py engine and bash task_04_network_ids/isolated.sh|Five replays and isolated live capture|[04-kali.txt](task_04/04-kali.txt)|
|E10|01|Startup|Before analysis|Empty table and disabled exports|[01-startup.png](task_01/01-startup.png)|
|E11|01|Dashboard|Analyze samples|Ten records, 484 IPv4 bytes|[02-overview.png](task_01/02-overview.png)|
|E12|01|Packet records|Table and DNS detail|Addresses, ports and time shown|[03-packets.png](task_01/03-packets.png)|
|E13|01|Charts|All labels|Five labels and ten time points|[04-distribution.png](task_01/04-distribution.png)|
|E14|01|Layer sizes|HTTP request|20 + 20 + 43 = 83 bytes|[05-details.png](task_01/05-details.png)|
|E15|01|Filter|HTTP selected|Two packets, 163 bytes|[06-filter.png](task_01/06-filter.png)|
|E16|01|UDP receipt|Send local message|19 application bytes received|[07-loopback.png](task_01/07-loopback.png)|
|E17|01|Statistics|After reset|Mean size 48.4 bytes|[08-summary.png](task_01/08-summary.png)|
|E18|01|Download|JSON after CSV|Two filtered HTTP rows|[09-export.png](task_01/09-export.png)|
|E19|01|Recovery|Injected invalid response|Retry guidance and cleared data|[10-error.png](task_01/10-error.png)|
|E20|01|Python tests|python run.py task1-test|16 passed, no failures or skips|[11-tests.txt](task_01/11-tests.txt)|
|E21|01|Mobile layout|390 px browser|Table scroll stays inside the page|[12-mobile.png](task_01/12-mobile.png)|
|E22|03|Loan workflow|python run.py task3-evidence|Ten observed CLI outcomes|[01-workflow.txt](task_03/01-workflow.txt)|
|E23|03|Loan tests|python run.py task3-test|19 passed including privacy and retry|[02-tests.txt](task_03/02-tests.txt)|
|E24|01|IPv4 capture|python3 run.py task1-isolated|One 47-byte packet matched UDP delivery|[13-kali.txt](task_01/13-kali.txt)|
|E25|03|POSIX storage|python3 run.py task3-test|19 passed as UID 65534|[03-kali.txt](task_03/03-kali.txt)|
|E26|03|Windows ACL|python task_03_secure_coding_review/check_acl.py|Temporary profile folder and file passed|[04-windows.txt](task_03/04-windows.txt)|
|E27|02|Firefox 141|task1-ui and browser.py|Both browser suites passed on Windows|[06-firefox.txt](task_02/06-firefox.txt)|
