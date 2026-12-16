# 12 of 18 muscle signal studies pair impairment and task tests

Prepared for Neubond by Rounak Das, 16 December 2026

In 18 upper limb studies after stroke, 15 name the Fugl–Meyer assessment and 13 name at least one of three practical task tests. 12 name both kinds of measure. These protocols can help a team planning a wearable study compare tests of movement with tests of what people can do with their hands.

## Data and checks

Pulled on 16 December 2026.

- [ClinicalTrials.gov structured records](https://clinicaltrials.gov/api/v2/studies?query.term=%22electromyographic%22+OR+%22myoelectric%22+OR+%22EMG%22+OR+%22sEMG%22&countTotal=true&pageSize=1000&fields=NCTId%2CBriefTitle%2CCondition%2CInterventionName%2CInterventionType%2CStudyType%2CPhase%2COverallStatus%2CLeadSponsorName%2CStartDate%2CEnrollmentCount%2CEnrollmentType%2CPrimaryCompletionDate%2CPrimaryCompletionDateType%2CResultsFirstPostDate%2CPrimaryOutcomeMeasure%2CPrimaryOutcomeTimeFrame%2CSecondaryOutcomeMeasure%2CSecondaryOutcomeTimeFrame%2CMinimumAge%2CMaximumAge%2CSex%2CLocationCountry%2CStudyFirstPostDate&query.cond=Stroke)

The search starts with stroke records mentioning EMG, electromyography or myoelectric technology. Each study must be interventional, mention an upper limb term in its title, conditions or intervention, and name the technology in the intervention itself. Primary and secondary measure names are searched for Fugl–Meyer and three task tests including their abbreviations. Each domain scores once.

Both domains first, then one and then neither. Within each group actual counts take priority, then larger enrolment and trial ID.

Some outcome names omit the scale or use a different spelling. The Action Research Arm Test, Box and Block Test and Wolf Motor Function Test are the three task measures here. An entry does not establish benefit, comparable devices or the use of a particular subscale.

## Reproduce the analysis

Use Python 3.12 and curl. In a new virtual environment run the following commands in this directory.

```sh
python analyse.py
python render.py
```

The analysis downloads public data into a local .cache directory. Use a fresh directory to check for source revisions. It writes data.csv, analysis.json and quality-report.txt, including ten rows sampled with seed 161226. The second script builds index.html. Open it directly in a browser. Data are embedded in the page and search works locally.

The published text reflects the dated extract. Check the findings, order and suggested follow-up questions before using a later release. Original data rights remain with the respective publishers.
