# Ethical Hacking Lab: Auditing Modern API Security (JWT & IDOR)

**Course:** Software Security (HK252) - HCMC University of Technology (HCMUT)
**Author:** Justus Izuchukwu Onuh 
**Student ID:** 2470477

## 📌 Project Overview
This repository contains a fully functional, controlled ethical hacking laboratory designed to demonstrate the exploitation and remediation of two critical OWASP web application vulnerabilities:
1. **Broken Access Control:** Insecure Direct Object Reference (IDOR)
2. **Cryptographic Failures:** Weak JSON Web Token (JWT) Signature Validation

The lab consists of three isolated components:
* `vulnerable-api`: A flawed backend demonstrating sequential integer IDOR and weak HMAC-SHA256 secrets.
* `attacker-tool`: An automated Python exploit script that forges tokens and extracts unauthorized data.
* `secured-api`: The remediated backend implementing UUIDv4, strong cryptographic keys, and strict Role-Based Access Control (RBAC).

> **⚠️ DISCLAIMER:** This project is strictly for academic and educational purposes. The exploitation techniques demonstrated here must only be used in authorized, isolated environments.

---

## 📂 Repository Structure

```text
ethical-hacking-lab/
├── README.md
├── attacker-tool/
│   └── exploit.py
├── secured-api/
│   └── main.py
└── vulnerable-api/
    ├── main.py
    └── requirements.txt
```

---

## ⚙️ Environment Setup & Prerequisites

This lab requires **Python 3.9+**. To ensure system stability and avoid dependency conflicts, all execution must be done inside an isolated Virtual Environment.

### 1. Create and Activate the Virtual Environment
Open your terminal at the root of the project (`ethical-hacking-lab/`) and run:
```bash
# Create the virtual environment
python3 -m venv venv

# Activate the virtual environment (macOS/Linux)
source venv/bin/activate
```
*(Note: Ensure `(venv)` appears at the beginning of your terminal prompt before proceeding).*

### 2. Install Dependencies
Navigate to the vulnerable API folder and install the required packages:
```bash
cd vulnerable-api
pip install -r requirements.txt
pip install requests sqlalchemy
```

---

## 🚀 Execution Guide: The Attack (Phase 1)

In this phase, we will spin up the flawed server and launch the exploit against it.

### Step 1: Start the Vulnerable Server
Ensure you are in the `vulnerable-api` directory with your `(venv)` activated, then run:
```bash
uvicorn main:app --reload
```
*The server will boot on `http://127.0.0.1:8000` and automatically generate a mock SQLite database with targetable data.*

### Step 2: Launch the Exploit
**Leave the server running.** Open a **NEW terminal window**, navigate to the project root, activate the virtual environment, and run the attack script:

```bash
cd /path/to/ethical-hacking-lab
source venv/bin/activate
cd attacker-tool
python3 exploit.py
```

**Expected Result:** 
The exploit will successfully forge a JWT, automate sequential GET requests (`/api/user/1`, `/api/user/2`, etc.), and print the stolen confidential database records (Status 200) to the console.

---

## 🛡️ Execution Guide: The Remediation (Phase 2)

In this phase, we will shut down the vulnerable server, start the secured architecture, and attempt the exact same attack to verify our defenses.

### Step 1: Stop the Vulnerable Server
Go back to your FIRST terminal window (where Uvicorn is running) and press `Ctrl + C` to terminate the process.

### Step 2: Start the Secured Server
Navigate out of the vulnerable folder and into the secured folder, then start the new server:
```bash
cd ../secured-api
uvicorn main:app --reload
```
*Notice: This server utilizes UUIDs, strict RBAC, and high-entropy cryptographic keys.*

### Step 3: Re-run the Exploit
Go back to your SECOND terminal window (where you ran the exploit) and execute the attack script one more time:
```bash
python3 exploit.py
```

**Expected Result:**
The exploit will completely fail. The server will actively reject the forged JWT and block the IDOR attempts, returning `403 Forbidden` errors for all requests. The API has been successfully audited and secured.

---

## 🛠️ Troubleshooting

**Error: `[Errno 48] Address already in use`**
If the Uvicorn server fails to start because Port 8000 is blocked by a "ghost" process, force-kill the port by running the following command in your terminal:
```bash
lsof -ti :8000 | xargs kill -9
```
Then, attempt to start the server again.