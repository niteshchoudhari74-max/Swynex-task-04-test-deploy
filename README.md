# Service Booking Website: Demo and QA

## Description

A responsive service booking demo built as a static website. All data is synthetic.

## Internship task details

SWYNEX Web Development Internship, **Task 04: Test and Deploy**. Test mobile, keyboard and failed requests before preview, and provide Demo and QA with validation evidence.

## Features

- Lists 24 services with ID, name, duration, price and available slot
- Search, slot filter, sorting, CSV or JSON data source
- Booking form with validation and a demo confirmation
- Loading, success, error and Retry states; simulated failed request
- Keyboard friendly, responsive layout

## Technologies

HTML5, CSS3, plain JavaScript. No libraries or backend. Python is used only for the local server and the optional test script.

## Folder structure

```
service-booking-task04/
├── index.html
├── css/style.css
├── js/script.js
├── data/            practice-data.csv, data-dictionary.csv, mock-input.json, validation-template.csv
├── tests/           run_tests.py, validation-results.csv, test-report.md, test-log.txt
├── screenshots/
├── README.md
├── DEMO-AND-QA.md
├── .gitignore
└── .nojekyll
```

## Setup and run

1. Install [VS Code](https://code.visualstudio.com/) and [Python](https://www.python.org/downloads/) (on Windows, tick **Add Python to PATH**).
2. Extract the ZIP. In VS Code choose **File > Open Folder** and select `service-booking-task04` (the folder that contains `index.html`).
3. Choose **Terminal > New Terminal** and run:

```
python -m http.server 8000
```

On Mac or Linux use `python3`.

4. Open http://localhost:8000 in the browser. Press `Ctrl+C` in the terminal to stop.

Do not double-click `index.html`: browsers block data loading from files.

## How to test

Manual:

| Test | What to do | What you should see |
|---|---|---|
| Normal booking | Choose a service, name `Demo User`, date tomorrow | Confirmation |
| Empty input | Submit an empty form | Three errors |
| Constraint | Type yesterday's date | "The date cannot be in the past." |
| Keyboard | Use only Tab, Enter, Space | Orange outline, booking works |
| Mobile | Press F12, then Ctrl+Shift+M, width 390 | No sideways scrolling |
| Failed request | Press Simulate failed request, then Retry | Error, then services return |

Automated (optional, needs Google Chrome; overwrites results and screenshots):

```
pip install playwright
python tests/run_tests.py
```

## Input data

`data/practice-data.csv`: 24 records, 5 fields. It is an unchanged copy of the supplied file, as are the other files in `data/`.

| Field | Meaning |
|---|---|
| service_id | Synthetic identifier, kept as text |
| name | Fictional name |
| duration_min | Duration in minutes |
| price | Price (no currency is given in the data dictionary) |
| available_slot | Time slot, HH:MM |

## Validation rules

- Service: must be selected from the loaded data.
- Demo name: 2 to 40 characters, English letters and spaces.
- Date: required, from today to 30 days ahead.
- Slot: taken from the data, not editable.
- Records with missing or invalid values stop loading with an error; they are never replaced.

## Original-to-output workflow

1. Original input: files in `data/` (unchanged).
2. The previous task's output was not supplied with this task, so a small baseline was rebuilt from the supplied input, as the learning guide allows.
3. Working output: `index.html`, `css/`, `js/`.
4. Evidence: `tests/` and `screenshots/`.

## Assumptions

- Each service has one daily slot.
- The name rule and 30-day limit are project rules chosen for this demo.
- "Today" means the date on the visitor's device.

## Limitations

No real bookings, storage or login. Tested only in headless Chrome with emulated screen sizes. See [DEMO-AND-QA.md](DEMO-AND-QA.md).

## Synthetic data declaration

All records are fictional practice data. No real customer or student data, API keys or passwords are used.

## Upload to GitHub

1. Sign in at github.com, press **New repository**, name it `service-booking-task04`, choose **Public**, and create it.
2. Easy way: click **uploading an existing file**, drag in everything **inside** the project folder (`index.html` must be at the top level), then **Commit changes**.

Or with Git, in the VS Code terminal (replace `YOUR-USERNAME`):

```
git init
git add .
git commit -m "Task 04: test and deploy"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/service-booking-task04.git
git push -u origin main
```

If Git asks who you are, run `git config --global user.name "Your Name"` and `git config --global user.email "you@example.com"`, then commit again.

## Deploy with GitHub Pages

1. In the repository open **Settings > Pages**.
2. Under **Build and deployment**, choose **Deploy from a branch**.
3. Select **main** and **/ (root)**, then **Save**.
4. Wait a few minutes, then open `https://YOUR-USERNAME.github.io/service-booking-task04/`.
5. On your phone, open that link and repeat the manual tests. Record the results in the test report.
