# Library loans (practice)

A small library app for practising branches, reviews, tests and a pipeline.

## Start it (Windows, cmd)

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements-dev.txt
    python -m pytest
    python -m flask --app library run

Then open http://127.0.0.1:5000

## Rules of the library

- A loan lasts 14 days. The day when it is due is still free.
- A late book costs 0.20 for each day.

## How we release

TODO (exercise 4)
