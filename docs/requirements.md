# Acceptance map
|Origin|Requirement|Implementation / check|Evidence location|
|---|---|---|---|
|Brief 1|Packet structure, flow, endpoints, protocols and contents|IPv4 fixtures / parser and browser|evidence/task_01/03-packets.png and 05-details.png|
|Brief 1|Network capture|Python packet socket on isolated lo, validated against own UDP delivery|[E24](../evidence/task_01/13-kali.txt)|
|Additional|Filtering, exports, layout, error recovery|task1-ui and task1-test|evidence/task_01/06-filter.png through 12-mobile.png|
|Brief 2|Email, sites, persuasion and safer habits|Lesson and detail buttons / browser|evidence/task_02/01-lesson.png and 02-signs.png|
|Brief 2|Real cases and quiz|Case notes and ten decisions / browser|evidence/task_02/03-review.png|
|Brief 3|Python application, manual defensive review, recommendations and remediation|[Loan Desk review](../task_03_secure_coding_review/docs/review.md) / task3-test|E22, E23, E25 and E26|
|Brief 4|IDS and alert rules|lab.yaml + lab.rules / engine|evidence/task_04/04-kali.txt|
|Brief 4|Continuous capture|isolated.sh / loopback namespace|evidence/task_04/04-kali.txt|
|Brief 4|Response and optional visualization|EVE reader / tests|E06, E07 and E09|
|Additional|Mobile, scoring, retries|browser suite|evidence/task_02/04-results.png and 05-mobile.png|
|Additional|Rotation, replay, sanitation|unit suite|evidence/task_04/03-tests.txt|
|Additional|Packaging and links|verify / archive review|docs/test-results.md|
