# Test Report: Task 04

Run date: 2026-12-26 09:36 | Headless Chrome 159.0.8154.112

These tests were run by the automated script `tests/run_tests.py` (written and run with the help of an AI assistant, Claude) on a local server. Mobile tests use an emulated screen size in Chrome, not a real phone.

Full log: [test-log.txt](test-log.txt). Results sheet: [validation-results.csv](validation-results.csv).

## Validation cases

### T01: Normal input

- **Scenario / input:** SERVICE-0001; name 'Demo User'; date 2026-12-28
- **Expected:** Loading state, then confirmation with slot 11:00
- **Observed:** Button showed 'Booking...'; confirmation: Demo booking confirmed Reference: DEMO-MY3WDL72 SERVICE-0001 (Sample A) for Demo User Date: 2026-12-28 at 11:00 This is a practice booking. Nothing was saved or sent.
- **Status:** PASS
- **Evidence:** [T01-valid-booking.png](../screenshots/T01-valid-booking.png)

### T02: Missing or empty input

- **Scenario / input:** All fields empty
- **Expected:** Three field errors and no confirmation
- **Observed:** Please select a service. / Please enter a demo name. / Please choose a complete date.; no confirmation
- **Status:** PASS
- **Evidence:** [T02-empty-input.png](../screenshots/T02-empty-input.png)

### T03: Constraint violation

- **Scenario / input:** SERVICE-0001; name 'Demo User'; date 2026-12-25 (yesterday)
- **Expected:** Error 'The date cannot be in the past.' and no confirmation
- **Observed:** The date cannot be in the past.; no confirmation
- **Status:** PASS
- **Evidence:** [T03-past-date.png](../screenshots/T03-past-date.png)

## Extra validation checks

| ID | Test | Observed | Status |
|---|---|---|---|
| V01 | Date today | accepted | PASS |
| V02 | Date +30 | accepted | PASS |
| V03 | Date +31 | rejected: The date cannot be more than 30 days ahead. | PASS |
| V04 | Name with digits | Use 2 to 40 English letters and spaces only. | PASS |

## Data and search

| ID | Test | Observed | Status |
|---|---|---|---|
| D01 | CSV shows 24 records | 24 cards | PASS |
| D02 | CSV and JSON records match | 24 CSV, 24 JSON, identical=True | PASS |
| D03 | JSON source shows 24 records | 24 cards | PASS |
| D04 | Search by ID | 1 card(s) for '0007' | PASS |
| D05 | Search with no match | No services match your search. | PASS |
| D06 | Slot filter 09:00 | 4 cards, expected 4 | PASS |

## Failed requests

| ID | Test | Observed | Status |
|---|---|---|---|
| F01 | Simulated 404 shows error, booking disabled | Could not load services. Request failed with status 404. booking disabled=True | PASS |
| F02 | Retry recovers | 24 cards after Retry | PASS |
| F03 | Network failure shows error | Could not load services. Failed to fetch | PASS |
| F04 | Missing value is reported, not replaced | Could not load services. Record 1 is missing "name". | PASS |
| F05 | No JavaScript crashes | 0 page errors | PASS |

## Keyboard

| ID | Test | Observed | Status |
|---|---|---|---|
| K01 | First Tab reaches skip link | Skip to main content | PASS |
| K02 | Tab reaches a card button with visible focus | outline: solid 3px | PASS |
| K03 | Enter selects a service | focus=customer, service=SERVICE-0001 | PASS |
| K04 | Space selects a service | focus=customer, service=SERVICE-0001 | PASS |
| K05 | Complete booking with keyboard only | date typed=2026-12-26; submit reached=True; confirmed=True | PASS |

## Mobile and responsive

| ID | Test | Observed | Status |
|---|---|---|---|
| M01 | Width 320px: no overflow, controls 44px or taller | overflow=0px, small controls=0 | PASS |
| M02 | Width 390px: no overflow, controls 44px or taller | overflow=0px, small controls=0 | PASS |
| M03 | Width 768px: no overflow, controls 44px or taller | overflow=0px, small controls=0 | PASS |
| M04 | Width 1280px: no overflow, controls 44px or taller | overflow=0px, small controls=0 | PASS |
| M05 | Touch booking at 390px | confirmation shown | PASS |

## Not tested

| Check | Status |
|---|---|
| Real Android phone or iPhone | NOT RUN |
| Firefox, Safari, Edge | NOT RUN |
| Screen reader (NVDA, TalkBack, VoiceOver) | NOT RUN |
| Live GitHub Pages site | NOT RUN |
| Manual testing by the student | NOT RUN |
