# 🛡️ CortexQA — AI-Augmented End-to-End Test Automation Framework

<p>
  <a href="https://github.com">
    <img src="https://github.com/badge.svg" alt="CortexQA CI">
  </a>
  <img src="https://shields.io" alt="Python">
  <img src="https://shields.io" alt="Playwright">
  <img src="https://shields.io" alt="Pytest">
  <img src="https://shields.io" alt="Locust">
</p>

**CortexQA** is a full-stack, production-grade QA automation framework combining **Web UI Automation**, **REST API Contract Validation**, **Performance Load Testing**, and **Automated AI Bug Triage** inside a continuous **GitHub Actions CI/CD** pipeline.

---

## 🏗️ Framework Architecture

```text
                    ┌──────────────────────────────────────────┐
                    │         GitHub Actions CI/CD Pipeline    │
                    │     (Automated Execution on Every Push)  │
                    └────────────────────┬─────────────────────┘
                                         │
                    ┌────────────────────▼─────────────────────┐
                    │       Pytest Parallel Engine (-n auto)   │
                    └───┬────────────────┬─────────────────┬───┘
                        │                │                 │
           ┌────────────▼───┐   ┌────────▼───────┐   ┌─────▼──────────┐
           │ Playwright POM │   │  REST API +    │   │ Locust Load    │
           │ (UI E2E Flows) │   │ Pydantic Schema│   │ Benchmark      │
           └────────────┬───┘   └────────┬───────┘   └────────────────┘
                        └────────┬───────┘
                                 ▼ (On Test Failure)
                    ┌──────────────────────────┐
                    │   AI Bug Triage Engine   │
                    │ (Google Gemini API Hook) │
                    └──────────────────────────┘
```

---

## 🚀 Key Capabilities & Tech Stack

| Layer | Technologies | Implementation Highlights |
| :--- | :--- | :--- |
| **Web UI Automation** | `Python`, `Playwright`, `Pytest` | Page Object Model (POM) testing authentication, cart state, and checkout tax/total math on *Sauce Demo* with trace retention on failure. |
| **API & Contract Testing** | `Requests`, `Pydantic` | End-to-end CRUD lifecycle (`POST /auth`, `POST/GET/DELETE /booking`) with strict JSON schema validation on *Restful-Booker*. |
| **Performance Testing** | `Locust` | Headless concurrent user load simulation measuring throughput (RPS) and p95/p99 response latency. |
| **AI-Assisted Engineering** | `Claude AI`, `Google Gemini API` | Prompt-driven test design (documented in `/prompts`) + custom `pytest_runtest_makereport` hook that auto-generates Jira-ready root-cause bug reports on failure. |
| **Reporting & CI/CD** | `pytest-html`, `pytest-xdist`, `GitHub Actions` | Parallel multi-worker execution generating interactive HTML test reports uploaded as CI artifacts. |

---

## 📂 Project Structure

```text
CortexQA/
├── .github/workflows/ci.yml   # Automated GitHub Actions CI/CD pipeline
├── pages/                     # Playwright Page Object Models (Base, Login, Inventory, Checkout)
├── tests/
│   ├── ui/                    # Parametrized auth & E2E checkout UI tests
│   └── api/                   # REST API & Pydantic contract validation tests
├── performance/
│   └── locustfile.py          # Locust concurrent load & latency benchmark
├── utils/
│   └── ai_triage.py           # Automated LLM failure triage & Jira bug report generator
├── prompts/                   # Structured AI prompts used with Claude during development
├── conftest.py                # Pytest failure hook & shared fixtures
├── pytest.ini                 # Pytest & HTML reporting configuration
└── requirements.txt           # Project dependencies
```

---

## ⚡ Quick Start

```bash
# 1. Clone the repository
git clone https://github.com
cd CortexQA

# 2. Install dependencies & Playwright browser
pip install -r requirements.txt
playwright install chromium

# 3. Configure environment variable (optional, for AI bug triage)
cp .env.example .env

# 4. Run UI & API suites in parallel
pytest -n auto

# 5. Run headless performance benchmark
locust -f performance/locustfile.py --headless -u 10 -r 2 -t 10s --html reports/locust.html
```
