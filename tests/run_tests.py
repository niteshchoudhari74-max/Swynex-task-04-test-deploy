"""Browser tests for the booking demo. Run from anywhere:  python tests/run_tests.py
Needs: pip install playwright  and Google Chrome installed.
Rewrites tests/validation-results.csv, tests/test-log.txt and screenshots/."""
import csv, datetime, functools, http.server, json, pathlib, threading
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOTS = ROOT / "screenshots"
SHOTS.mkdir(exist_ok=True)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args): pass

server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{server.server_address[1]}/index.html"
log, cases = [], []

def check(test_id, name, passed, observed):
    log.append(f"{test_id} | {'PASS' if passed else 'FAIL'} | {name} | observed: {observed}")

def ready(page):
    page.goto(URL)
    page.wait_for_selector(".card")

def case(test_id, title, inputs, expected, observed, passed, shot):
    cases.append([test_id, title, inputs, expected, observed, "PASS" if passed else "FAIL", f"screenshots/{shot}"])
    check(test_id, title, passed, observed)

def errors_shown(page):
    return " / ".join(t for t in page.locator(".field-error").all_inner_texts() if t)

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    log.append(f"Run date: {datetime.datetime.now():%Y-%m-%d %H:%M} | Headless Chrome {browser.version}")
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    js_errors = []
    page.on("pageerror", lambda e: js_errors.append(str(e)))
    ready(page)
    today = datetime.date.fromisoformat(page.get_attribute("#date", "min"))

    # Data
    n = page.locator(".card").count()
    check("D01", "CSV shows 24 records", n == 24, f"{n} cards")
    rows = list(csv.DictReader(open(ROOT / "data/practice-data.csv", encoding="utf-8-sig")))
    js = json.load(open(ROOT / "data/mock-input.json"))
    same = rows == [{k: str(v) for k, v in r.items()} for r in js]
    check("D02", "CSV and JSON records match", same, f"{len(rows)} CSV, {len(js)} JSON, identical={same}")
    page.select_option("#source", "data/mock-input.json")
    page.wait_for_selector(".card")
    n = page.locator(".card").count()
    check("D03", "JSON source shows 24 records", n == 24, f"{n} cards")
    page.screenshot(path=SHOTS / "desktop-home.png")
    page.fill("#search", "0007")
    n = page.locator(".card").count()
    check("D04", "Search by ID", n == 1, f"{n} card(s) for '0007'")
    page.fill("#search", "zzz")
    text = page.inner_text("#count")
    check("D05", "Search with no match", "No services" in text, text)
    page.fill("#search", "")
    page.select_option("#slot-filter", "09:00")
    n = page.locator(".card").count()
    want = sum(r["available_slot"] == "09:00" for r in rows)
    check("D06", "Slot filter 09:00", n == want, f"{n} cards, expected {want}")

    # Validation: T01 to T03
    ready(page)
    date = (today + datetime.timedelta(days=2)).isoformat()
    page.select_option("#service", "SERVICE-0001")
    page.fill("#customer", "Demo User")
    page.fill("#date", date)
    page.click("#submit")
    busy = page.inner_text("#submit")
    page.wait_for_selector("#confirmation:not([hidden])")
    text = page.inner_text("#confirmation")
    page.screenshot(path=SHOTS / "T01-valid-booking.png")
    case("T01", "Normal input", f"SERVICE-0001; name 'Demo User'; date {date}",
         "Loading state, then confirmation with slot 11:00",
         f"Button showed '{busy}'; confirmation: {' '.join(text.split())}",
         busy == "Booking..." and "confirmed" in text and "11:00" in text, "T01-valid-booking.png")

    ready(page)
    page.click("#submit")
    seen = errors_shown(page)
    hidden = page.locator("#confirmation").is_hidden()
    page.screenshot(path=SHOTS / "T02-empty-input.png")
    case("T02", "Missing or empty input", "All fields empty",
         "Three field errors and no confirmation", seen + ("; no confirmation" if hidden else "; confirmation shown"),
         page.locator('[aria-invalid="true"]').count() == 3 and hidden, "T02-empty-input.png")

    ready(page)
    past = (today - datetime.timedelta(days=1)).isoformat()
    page.select_option("#service", "SERVICE-0001")
    page.fill("#customer", "Demo User")
    page.fill("#date", past)
    page.click("#submit")
    seen = errors_shown(page)
    hidden = page.locator("#confirmation").is_hidden()
    page.screenshot(path=SHOTS / "T03-past-date.png")
    case("T03", "Constraint violation", f"SERVICE-0001; name 'Demo User'; date {past} (yesterday)",
         "Error 'The date cannot be in the past.' and no confirmation",
         seen + ("; no confirmation" if hidden else "; confirmation shown"),
         "past" in seen and hidden, "T03-past-date.png")

    for test_id, name, days, valid in [("V01", "Date today", 0, True), ("V02", "Date +30", 30, True), ("V03", "Date +31", 31, False)]:
        ready(page)
        page.select_option("#service", "SERVICE-0001")
        page.fill("#customer", "Demo User")
        page.fill("#date", (today + datetime.timedelta(days=days)).isoformat())
        page.click("#submit")
        page.wait_for_timeout(900)
        ok = page.locator("#confirmation").is_visible()
        check(test_id, name, ok == valid, "accepted" if ok else "rejected: " + errors_shown(page))
    ready(page)
    page.fill("#customer", "User123")
    page.click("#submit")
    text = page.inner_text("#customer-error")
    check("V04", "Name with digits", "letters" in text, text)

    # Failed requests
    ready(page)
    page.click("#simulate")
    page.wait_for_selector("#error:not([hidden])")
    text = page.inner_text("#error-text")
    off = page.locator("#submit").is_disabled()
    page.screenshot(path=SHOTS / "F01-failed-request.png")
    check("F01", "Simulated 404 shows error, booking disabled", "404" in text and off, f"{text} booking disabled={off}")
    page.click("#retry")
    page.wait_for_selector(".card")
    n = page.locator(".card").count()
    check("F02", "Retry recovers", n == 24 and page.locator("#error").is_hidden(), f"{n} cards after Retry")
    page.route("**/practice-data.csv", lambda route: route.abort())
    page.click("#reload")
    page.wait_for_selector("#error:not([hidden])")
    text = page.inner_text("#error-text")
    check("F03", "Network failure shows error", "Could not load" in text, text)
    page.unroute("**/practice-data.csv")
    page.route("**/practice-data.csv", lambda route: route.fulfill(body="service_id,name,duration_min,price,available_slot\nSERVICE-0001,,84,306,11:00\n"))
    page.click("#retry")
    page.wait_for_selector("#error:not([hidden])")
    text = page.inner_text("#error-text")
    check("F04", "Missing value is reported, not replaced", "missing" in text, text)
    page.unroute("**/practice-data.csv")
    check("F05", "No JavaScript crashes", not js_errors, js_errors or "0 page errors")

    # Keyboard only
    ready(page)
    page.keyboard.press("Tab")
    first = page.evaluate("document.activeElement.textContent")
    page.screenshot(path=SHOTS / "K01-skip-link-focus.png")
    check("K01", "First Tab reaches skip link", "Skip" in first, first)

    def tab_to(selector):
        for _ in range(60):
            if page.evaluate("s => document.activeElement.matches(s)", selector):
                return True
            page.keyboard.press("Tab")
        return False

    reached = tab_to(".card button")
    outline = page.evaluate("getComputedStyle(document.activeElement).outlineStyle + ' ' + getComputedStyle(document.activeElement).outlineWidth")
    page.screenshot(path=SHOTS / "K02-focus-visible.png")
    check("K02", "Tab reaches a card button with visible focus", reached and outline == "solid 3px", f"outline: {outline}")
    for test_id, key in [("K03", "Enter"), ("K04", "Space")]:
        ready(page)
        tab_to(".card button")
        page.keyboard.press(key)
        active = page.evaluate("document.activeElement.id")
        value = page.input_value("#service")
        check(test_id, f"{key} selects a service", active == "customer" and value == "SERVICE-0001", f"focus={active}, service={value}")
    page.keyboard.type("Demo User")
    tab_to("#date")
    # Date typing order depends on browser locale; headless Chrome uses month, day, year.
    page.keyboard.type(f"{today:%m%d%Y}")
    typed = page.input_value("#date")
    reached = tab_to("#submit")
    page.keyboard.press("Enter")
    page.wait_for_timeout(900)
    ok = page.locator("#confirmation").is_visible()
    check("K05", "Complete booking with keyboard only", ok, f"date typed={typed}; submit reached={reached}; confirmed={ok}")
    page.screenshot(path=SHOTS / "K05-keyboard-booking.png")

    # Mobile and tablet (emulated)
    for test_id, width, height, shot in [("M01", 320, 640, "M01-mobile-320.png"), ("M02", 390, 844, "M02-mobile-390.png"), ("M03", 768, 1024, "M03-tablet-768.png"), ("M04", 1280, 900, "M04-desktop-1280.png")]:
        context = browser.new_context(viewport={"width": width, "height": height}, has_touch=width < 900, is_mobile=width < 900)
        m = context.new_page()
        ready(m)
        extra = m.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        small = m.evaluate("[...document.querySelectorAll('button,input,select')].filter(e => e.offsetParent && e.getBoundingClientRect().height < 44).length")
        m.screenshot(path=SHOTS / shot)
        check(test_id, f"Width {width}px: no overflow, controls 44px or taller", extra <= 0 and small == 0, f"overflow={extra}px, small controls={small}")
        if width == 390:
            m.locator(".card button").first.tap()
            m.fill("#customer", "Demo User")
            m.fill("#date", today.isoformat())
            m.locator("#submit").tap()
            m.wait_for_selector("#confirmation:not([hidden])")
            m.screenshot(path=SHOTS / "M05-mobile-booking.png")
            check("M05", "Touch booking at 390px", True, "confirmation shown")
        context.close()
    browser.close()
server.shutdown()

with open(ROOT / "tests/validation-results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["test_id", "test_case", "input", "expected", "observed", "pass_fail", "evidence"])
    w.writerows(cases)
(ROOT / "tests/test-log.txt").write_text("\n".join(log) + "\n")
print("\n".join(log))
