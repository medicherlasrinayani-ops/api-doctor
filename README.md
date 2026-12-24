🩺 API Doctor — Automated Cloud API Health & SSL Auditor

A cloud-hosted API monitoring and live diagnostic tool built with **Python, Flask, SQLite, Linux, and Microsoft Azure**.

🚀 What It Does
- 0–100 Health Score Engine (`doctor.py`): Audits REST APIs for HTTP status codes, response latency (ms), and SSL/TLS certificate days remaining, converting raw metrics into a single 0–100 Health Score.
- 24/7 Automated Background Monitoring (`cron`): Runs automatically every 5 minutes on an Azure Ubuntu VM and logs historical performance into a SQLite database (`health_history.db`).
- Live On-Demand Web Auditor (`app.py`): Provides a Flask web interface where users can enter any live REST API URL for real-time health diagnosis.

🛠️ Tech Stack
- Cloud & OS: Microsoft Azure Virtual Machine (Ubuntu Server 24.04 LTS), Azure Network Security Groups (NSG)
- Backend & Scripting: Python 3, Flask, Requests, PyYAML, SSL/Socket libraries
- Database & Automation: SQLite, Linux `cron`, Git/GitHub

📸 Live Deployment Screenshots
![Azure VM Running](azure-vm.png.png)
![Healthy API 100/100](live-dashboard.png.png)
![Degraded API 50/100](Live%20dashboard%201.png)
![Failed API 0/100](Live%20dashboard%202.png)



