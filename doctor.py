import sqlite3
import time
import ssl
import socket
from datetime import datetime, timezone
from urllib.parse import urlparse
import requests
import yaml


def init_db():
    """Creates the database file and table if they don't exist yet."""
    conn = sqlite3.connect("health_history.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            api_name TEXT,
            url TEXT,
            status_code INTEGER,
            latency_ms INTEGER,
            ssl_days_left INTEGER,
            health_score INTEGER
        )
    """)
    conn.commit()
    conn.close()


def get_ssl_days_left(url):
    parsed = urlparse(url)
    hostname = parsed.hostname
    if parsed.scheme != "https" or not hostname:
        return 0

    context = ssl.create_default_context()
    try:
        with socket.create_connection((hostname, 443), timeout=5) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                expiry_str = cert["notAfter"]
                expiry_date = datetime.strptime(expiry_str, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
                return (expiry_date - datetime.now(timezone.utc)).days
    except Exception:
        return 0


def calculate_health_score(status_code, latency_ms, ssl_days):
    if status_code != 200:
        return 0

    score = 100
    if latency_ms > 2000:
        score -= 40
    elif latency_ms > 1000:
        score -= 20
    elif latency_ms > 500:
        score -= 10

    if ssl_days < 7:
        score -= 40
    elif ssl_days < 30:
        score -= 15

    return max(score, 0)


def run_audit():
    init_db()
    with open("endpoints.yaml", "r") as file:
        config = yaml.safe_load(file)

    conn = sqlite3.connect("health_history.db")
    cursor = conn.cursor()
    now = datetime.now(timezone.utc).isoformat()

    print("\n--- API DOCTOR HEALTH REPORT ---")
    for api in config["apis"]:
        name = api["name"]
        url = api["url"]

        start_time = time.time()
        try:
            response = requests.get(url, timeout=10)
            latency_ms = round((time.time() - start_time) * 1000)
            status = response.status_code
        except Exception:
            latency_ms = 0
            status = 0

        ssl_days = get_ssl_days_left(url)
        health_score = calculate_health_score(status, latency_ms, ssl_days)

        cursor.execute("""
            INSERT INTO audits (timestamp, api_name, url, status_code, latency_ms, ssl_days_left, health_score)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (now, name, url, status, latency_ms, ssl_days, health_score))

        print(f"[{name}] Status: {status} | Speed: {latency_ms}ms | SSL Left: {ssl_days} days --> HEALTH SCORE: {health_score}/100")

    conn.commit()
    conn.close()
    print("Saved results to health_history.db!")


if __name__ == "__main__":
    run_audit()
