# Bounty Data Cleaner

A small Python CLI for cleaning, scoring, and sorting bounty task exports.

## Why it exists

This repo is meant to show practical scripting and data-processing ability for bounty applications. It focuses on a realistic workflow:

- read exported task data
- normalize messy fields
- remove duplicates
- calculate a simple priority score
- output a ranked CSV for review

## Features

- CSV input and output
- duplicate removal by title + project
- payout parsing from mixed text
- deadline urgency scoring
- skill matching for frontend, script, data, and rust tasks

## Run

```bash
python clean_bounties.py sample_input.csv ranked_bounties.csv --preferred frontend script data
```

## Output columns

- `title`
- `project`
- `skills`
- `payout_usd`
- `deadline_days`
- `effort`
- `priority_score`

## Suggested positioning

Use this repo when applying to script, automation, and lightweight data-processing bounties.
