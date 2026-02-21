# Agent Analyzer SDK

A comprehensive SDK, CLI, and Web Application for analyzing, securing, and profiling AI Agents and Model Context Protocol (MCP) servers.

## Features

- **Static Security Analysis:** Uses `bandit` under the hood to detect common security issues in Python code.
- **Data Leak Detection:** Scans code and configuration files for exposed secrets and PII (API keys, tokens, etc.).
- **Spec Validation:** Validates an agent's implementation against an expected JSON specification, suggesting missing tools or features.
- **Runtime Profiling:** Provides decorators and CLI wrappers to measure execution time, memory usage (RSS), and average CPU utilization.
- **Rich Reporting:** Generates beautiful, interactive HTML reports (powered by TailwindCSS and Chart.js) or machine-readable JSON reports.
- **Multiple Interfaces:** Use it as a Python module, a CLI tool (ideal for CI/CD), or host it as a Web App service.

## Installation

This project uses [Poetry](https://python-poetry.org/).

```bash
git clone https://github.com/your-org/analyzer.git
cd analyzer
poetry install
```

## Usage

### 1. Command Line Interface (CLI)
The CLI is perfect for integrating into your CI/CD pipelines as an automated check.

```bash
# Generate a JSON report
poetry run python -m agent_analyzer.cli my_agent_script.py

# Generate a visual HTML report and save it
poetry run python -m agent_analyzer.cli my_agent_script.py --format html --output report.html

# Run the target script and profile its execution (memory, CPU, time)
poetry run python -m agent_analyzer.cli my_agent_script.py --profile
```

### 2. Web Application
Host the analyzer as an internal service where developers can upload their agent scripts for instant visual feedback.

```bash
poetry run uvicorn web.app:app --host 0.0.0.0 --port 8000
```
Then visit `http://localhost:8000` in your browser.

### 3. Programmatic Use (SDK)
You can embed the analyzer directly into your IDE plugins (IntelliJ, VSCode) or custom test runners.

```python
from agent_analyzer.cli import run_analysis
from agent_analyzer.reporting.formatter import HTMLFormatter

# Run analysis
report = run_analysis("path/to/my_agent.py", run_profile=True)

# Print any security findings
for finding in report.security_findings:
    print(f"Warning: {finding.severity} - {finding.description}")

# Generate HTML
html_content = HTMLFormatter.format(report)
with open("output.html", "w") as f:
    f.write(html_content)
```

## Docker Deployment

Build the Docker image:
```bash
docker build -t analyzer .
```

Run the Web App via Docker:
```bash
docker run -p 8000:8000 analyzer
```

Run the CLI via Docker:
```bash
docker run -it -v $(pwd):/workspace analyzer python -m agent_analyzer.cli /workspace/my_agent.py
```

## CI/CD Integration Example (GitHub Actions)

```yaml
name: Agent Analysis
on: [push]

jobs:
  analyze:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install Dependencies
        run: pip install poetry && poetry install
      - name: Run Agent Analyzer
        run: poetry run python -m agent_analyzer.cli my_agent.py --format json --output report.json
      # Optional: parse report.json and fail build if CRITICAL issues are found
```
