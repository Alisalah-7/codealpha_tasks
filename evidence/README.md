# Evidence register

Observed 16 December 2026. PNG states captured by python run.py evidence. TXT files contain terminal output. E09 contains selected guest console lines. Test traffic was synthetic.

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
