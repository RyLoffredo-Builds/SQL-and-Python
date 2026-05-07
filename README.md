# Snowflake Environment Auditor

## Overview
This project serves as a foundational utility for testing and auditing a connection to a Snowflake data warehouse. It is designed to securely authenticate, connect, and query the active session state (version, role, warehouse, and database) using Python.

As an IT professional transitioning into Data Architecture & Engineering, demonstrating secure enterprise connectivity is critical. This script bridges Python automation and SQL execution while enforcing strict security practices (e.g., zero hardcoded credentials).

## Why This Matters (Portfolio Highlights)
- **Security First:** Utilizes `python-dotenv` to separate sensitive credentials from source code, mitigating secret-leak risks.
- **Robust Error Handling:** Employs standard `try/except/finally` blocks to gracefully handle connection timeouts, authentication failures, and ensure database connections are safely closed to prevent resource leaks.
- **Clean Architecture:** Modular, heavily commented Python functions that separate configuration loading from business logic, making the codebase highly readable and maintainable.

## Prerequisites
- Python 3.8+
- A Snowflake account with basic query execution privileges.

## Setup & Installation

1. **Clone or Download the Repository**
   Ensure all files are located in your local project directory.

2. **Set Up a Virtual Environment (Recommended)**
   Isolate your Python dependencies to avoid system-wide conflicts.
   ```bash
   python -m venv venv
   ```
   *Activate the virtual environment:*
   - **Windows:** `venv\Scripts\activate`
   - **macOS/Linux:** `source venv/bin/activate`

3. **Install Dependencies**
   Install the necessary Python packages using pip:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment Variables**
   - Locate the `.env.example` file in the root directory.
   - Copy and rename it to `.env`.
   - Open `.env` and populate it with your actual Snowflake credentials. **(Note: The `.env` file should remain excluded from version control via `.gitignore`)**.

## Usage

Execute the script from your terminal:

```bash
python snowflake_env_auditor.py
```

### Expected Output
The script logs the connection attempt and, upon success, outputs a clean audit report to the console:

```text
2026-05-07 10:55:00,000 - INFO - Starting Snowflake Environment Auditor...
2026-05-07 10:55:00,005 - INFO - Attempting to connect to Snowflake...
2026-05-07 10:55:01,234 - INFO - Successfully connected to Snowflake!
2026-05-07 10:55:01,235 - INFO - Executing environment audit query...

=============================================
❄️  SNOWFLAKE ENVIRONMENT AUDIT REPORT ❄️
=============================================
Snowflake Version : 8.15.0
Active Role       : SYSADMIN
Active Warehouse  : COMPUTE_WH
Active Database   : DEMO_DB
=============================================

2026-05-07 10:55:01,800 - INFO - Snowflake connection closed safely.
2026-05-07 10:55:01,801 - INFO - Script execution finished.
```
