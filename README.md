# SauceDemo Playwright Automation Framework

![Playwright Automated Tests CI/CD](https://github.com/tmduyen1884/saucedemo_playwright_project/actions/workflows/playwright.yml/badge.svg)

A Python test automation project built with **Playwright** and **Pytest**. It covers UI tests for [SauceDemo](https://www.saucedemo.com/) using the Page Object Model, plus API tests, network mocking and several advanced UI scenarios. Results are reported with **Allure**, and tests run automatically on **GitHub Actions**.

## Tech Stack

- Python, Pytest, Playwright (sync API), `pytest-playwright`
- `allure-pytest` for reporting
- GitHub Actions for CI

Pinned versions are listed in `requirements.txt`. It also lists `pytest-xdist`, `pytest-rerunfailures`, `pytest-html`, `pytest-base-url` and `python-dotenv`, but the current code does not use them.

## What Is Covered

| File | Scope |
|---|---|
| `tests/test_login.py` | Login success, locked-out user, data-driven invalid credentials (5 cases from JSON), logout |
| `tests/test_api.py` | REST API tests (GET / POST / PUT / DELETE) against `jsonplaceholder.typicode.com` using Playwright `APIRequestContext` |
| `tests/test_mock_network.py` | Blocks image requests with `page.route()` and checks the inventory page still renders 6 products |
| `tests/test_complex_ui.py` | New tab/popup, JS alert/confirm/prompt dialogs, file upload and download, iframe (uses `the-internet.herokuapp.com`) |
| `tests/test_setup.py` | Logs in once and saves the session to `data/state.json` (storage state) |

Other details:

- UI login tests run on an emulated **iPhone 14 Pro Max** in **dark mode** (see `page_context` in `conftest.py`).
- Page Objects use `@allure.step` so each action appears as a step in the report.
- Reusable logged-in fixtures (`logged_in_context`, `logged_in_page`, `logged_in_inventory_page`) load `data/state.json`. No test uses them yet.

## Project Structure

```
.
├── .github/workflows/playwright.yml   # CI pipeline
├── conftest.py                        # Shared fixtures (test data, mobile context, page objects, storage state)
├── data/
│   └── test_data.json                 # Test data for login tests
├── pages/
│   ├── base_page.py                   # Common actions (click, fill, get_text, wait, ...)
│   ├── login_page.py                  # LoginPage (POM)
│   └── inventory_page.py              # InventoryPage (POM)
├── tests/
│   ├── test_login.py
│   ├── test_api.py
│   ├── test_mock_network.py
│   ├── test_complex_ui.py
│   └── test_setup.py
└── requirements.txt
```

## Setup

```bash
git clone https://github.com/tmduyen1884/saucedemo_playwright_project.git
cd saucedemo_playwright_project

python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

pip install -r requirements.txt
playwright install chromium
```

## Running Tests

```bash
# Run everything
pytest tests/ -v

# Run one file
pytest tests/test_login.py -v

# Watch the browser
pytest tests/test_login.py --headed

# Same options as CI, with Allure results
pytest tests/ -v --tracing=retain-on-failure --screenshot=only-on-failure --alluredir=allure-results
```

Tests call public websites (saucedemo.com, jsonplaceholder.typicode.com, the-internet.herokuapp.com), so an internet connection is required.

## Allure Report

Requires the [Allure command-line tool](https://allurereport.org/docs/install/), which is not installed by `requirements.txt`.

```bash
# 1. Run tests and write results
pytest tests/ --alluredir=allure-results

# 2. Open the report in a browser
allure serve allure-results
```

<!-- TODO: Add a screenshot of the Allure report, e.g. docs/allure-overview.png -->
<!-- ![Allure report overview](docs/allure-overview.png) -->

## CI/CD (GitHub Actions)

Workflow: `.github/workflows/playwright.yml`

- **Triggers:** push and pull request to `main`/`master`, and manual run (`workflow_dispatch`)
- **Runner:** `ubuntu-latest`, Python 3.11, pip cache enabled, 30-minute timeout
- **Steps:** checkout → install dependencies → `playwright install --with-deps chromium` → run `pytest tests/` with Allure output, trace and screenshot on failure
- **Artifacts (kept 14 days):**
  - `allure-results` — always uploaded
  - `failure-traces-and-screenshots` (`test-results/`) — uploaded only when the run fails

The workflow uploads raw Allure results only. It does not build or publish the HTML report; download the artifact and run `allure serve` locally.
