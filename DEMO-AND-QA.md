# Demo and QA

## Demo overview

A static service booking page that reads 24 synthetic services, lets you search, filter and sort them, and makes a pretend booking. Nothing is sent or saved.

Demo script (about 2 minutes):

1. Start the local server (see README) and open the page.
2. Search `0007`, then clear it. Filter by slot `09:00`.
3. Press **Book this service**, enter `Demo User` and a date, then **Confirm booking**.
4. Press **Confirm booking** on the empty form to show the errors.
5. Press **Simulate failed request**, then **Retry**.

## Testing procedure

Run date: 2026-12-26 09:36 | Headless Chrome 159.0.8154.112

These tests were run by the automated script `tests/run_tests.py` (written and run with the help of an AI assistant, Claude) on a local server. Mobile tests use an emulated screen size in Chrome, not a real phone.

To repeat: `pip install playwright`, then `python tests/run_tests.py` (needs Google Chrome). It overwrites the results and screenshots with your own run.

## Mobile test details

Steps: open at 320, 390, 768 and 1280 px; check for sideways scrolling and control height (44 px or more); make a booking by touch at 390 px.

| ID | Test | Observed | Status |
|---|---|---|---|
| M01 | Width 320px: no overflow, controls 44px or taller | overflow=0px, small controls=0 | PASS |
| M02 | Width 390px: no overflow, controls 44px or taller | overflow=0px, small controls=0 | PASS |
| M03 | Width 768px: no overflow, controls 44px or taller | overflow=0px, small controls=0 | PASS |
| M04 | Width 1280px: no overflow, controls 44px or taller | overflow=0px, small controls=0 | PASS |
| M05 | Touch booking at 390px | confirmation shown | PASS |

## Keyboard test details

Steps: use only Tab, Shift+Tab, Enter and Space; check that the orange focus outline is always visible.

| ID | Test | Observed | Status |
|---|---|---|---|
| K01 | First Tab reaches skip link | Skip to main content | PASS |
| K02 | Tab reaches a card button with visible focus | outline: solid 3px | PASS |
| K03 | Enter selects a service | focus=customer, service=SERVICE-0001 | PASS |
| K04 | Space selects a service | focus=customer, service=SERVICE-0001 | PASS |
| K05 | Complete booking with keyboard only | date typed=2026-12-26; submit reached=True; confirmed=True | PASS |

## Failed request test details

Steps: press **Simulate failed request** (the page asks your local site for a file that does not exist, so it gets a 404). The script also blocks the request and supplies a row with a missing value.

| ID | Test | Observed | Status |
|---|---|---|---|
| F01 | Simulated 404 shows error, booking disabled | Could not load services. Request failed with status 404. booking disabled=True | PASS |
| F02 | Retry recovers | 24 cards after Retry | PASS |
| F03 | Network failure shows error | Could not load services. Failed to fetch | PASS |
| F04 | Missing value is reported, not replaced | Could not load services. Record 1 is missing "name". | PASS |
| F05 | No JavaScript crashes | 0 page errors | PASS |

## Validation results

| ID | Test | Expected | Status | Evidence |
|---|---|---|---|---|
| T01 | Normal input | Loading state, then confirmation with slot 11:00 | PASS | [T01-valid-booking.png](screenshots/T01-valid-booking.png) |
| T02 | Missing or empty input | Three field errors and no confirmation | PASS | [T02-empty-input.png](screenshots/T02-empty-input.png) |
| T03 | Constraint violation | Error 'The date cannot be in the past.' and no confirmation | PASS | [T03-past-date.png](screenshots/T03-past-date.png) |

Inputs and observed results are in [tests/test-report.md](tests/test-report.md).

## Evidence references

| Area | Screenshots |
|---|---|
| Home page | [desktop-home.png](screenshots/desktop-home.png) |
| Validation | [T01-valid-booking.png](screenshots/T01-valid-booking.png), [T02-empty-input.png](screenshots/T02-empty-input.png), [T03-past-date.png](screenshots/T03-past-date.png) |
| Failed request | [F01-failed-request.png](screenshots/F01-failed-request.png) |
| Keyboard | [K01-skip-link-focus.png](screenshots/K01-skip-link-focus.png), [K02-focus-visible.png](screenshots/K02-focus-visible.png), [K05-keyboard-booking.png](screenshots/K05-keyboard-booking.png) |
| Mobile and responsive | [M01-mobile-320.png](screenshots/M01-mobile-320.png), [M02-mobile-390.png](screenshots/M02-mobile-390.png), [M03-tablet-768.png](screenshots/M03-tablet-768.png), [M04-desktop-1280.png](screenshots/M04-desktop-1280.png), [M05-mobile-booking.png](screenshots/M05-mobile-booking.png) |

## Known issues and limitations

| Check | Status |
|---|---|
| Real Android phone or iPhone | NOT RUN |
| Firefox, Safari, Edge | NOT RUN |
| Screen reader (NVDA, TalkBack, VoiceOver) | NOT RUN |
| Live GitHub Pages site | NOT RUN |
| Manual testing by the student | NOT RUN |

- On phones the booking form is below all the service cards. The **Book this service** button jumps to it.
- Bookings are not saved; the same slot can be booked again.
- The name field accepts English letters and spaces only.
- The CSV reader does not support commas or quotes inside values.
