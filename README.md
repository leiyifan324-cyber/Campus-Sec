# CampusSec Lab: Campus Marketplace Web Penetration Testing Project

## Overview

CampusSec Lab is a local web penetration testing project built around a simulated campus second-hand marketplace. It demonstrates how to identify, reproduce, remediate, and retest three common web application vulnerabilities in an intentionally controlled environment.

> Scope and authorization: Test only the application running locally at `http://127.0.0.1:5000`. Do not use the requests or payloads in this project against any system without explicit written authorization.

## Project Highlights

- **Project:** CampusSec Lab - Local Web Penetration Testing and Remediation Validation
- **Tech Stack:** Python, Flask, SQLite, HTML/CSS, `unittest`
- **Summary:** Built a local vulnerable web application that simulates campus trading workflows; validated SQL injection, reflected XSS, and IDOR flaws; implemented secure comparison paths using parameterized queries, output encoding, and object-level authorization checks; and added automated regression tests to verify remediation.
- **Deliverables:** Three vulnerability demonstrations, three remediation comparisons, four automated regression tests, and a detailed project guide.

## Project Structure

```text
CyberSec_Internship_Pentest_Lab/
|-- app.py                         # Flask application and vulnerable/secure logic
|-- requirements.txt               # Python dependencies
|-- run_lab.bat                    # One-click Windows launcher
|-- templates/                     # HTML templates
|-- static/style.css               # Frontend styles
|-- data/                          # Locally generated SQLite database and logs
|-- tests/test_security_lab.py     # Automated regression tests
|-- docs/
|   |-- *.docx                     # Detailed project and reproduction guide
|   `-- generate_report.py         # DOCX generator
```

## Quick Start

1. Double-click `run_lab.bat`. The script creates a `.venv` environment and installs the required dependencies.
2. Open `http://127.0.0.1:5000` in a browser.
3. Use the reset button on the home page whenever you need to restore the initial demonstration data.

To start the lab manually in PowerShell:

```powershell
cd D:\CyberSec_Internship_Pentest_Lab
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

## Vulnerability Demonstrations

| Vulnerability | Endpoint | Local Lab Input or Action | Vulnerable Mode Result | Secure Mode Result |
|---|---|---|---|---|
| SQL Injection | `/lab/sqli/search` | Enter `' OR 1=1 -- ` | Returns all three product records | Returns zero matching records |
| Reflected XSS | `/lab/xss/feedback` | Enter `<script>document.body.dataset.xss='triggered'</script>` | Executes the test script in the page | Displays the tag as text only |
| IDOR | `/lab/idor/order/1002` | Log in as `alice / alice123` and access Bob's order | Exposes Bob's address and phone number | Returns `403 Forbidden` |

## Automated Retesting

```powershell
cd D:\CyberSec_Internship_Pentest_Lab
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Expected result: `Ran 4 tests ... OK`.

## Security Controls Demonstrated

| Issue | Root Cause | Remediation |
|---|---|---|
| SQL Injection | User input is concatenated into a SQL statement | Parameterized SQL queries |
| Reflected XSS | Untrusted content is rendered as HTML | Context-aware output encoding |
| IDOR | Object IDs are accepted without ownership validation | Server-side object-level authorization |

## Presentation Outline

1. Explain the authorization boundary: this is a self-built local laboratory environment.
2. Demonstrate each vulnerable behavior and identify the technical root cause.
3. Compare the secure implementation and explain why the mitigation works.
4. Run the regression tests to show that the remediation has been validated.

## Learning Path

1. Start with SQL injection to understand how data can be interpreted as query logic.
2. Study XSS to understand why untrusted content must be encoded for its output context.
3. Study IDOR to understand the difference between authentication and authorization.
4. Run the automated retests to practice closing the security validation loop.
