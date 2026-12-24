from flask import Flask, request, render_template_string
import time
import requests
from doctor import get_ssl_days_left, calculate_health_score

app = Flask(__name__)

HTML = """
<!doctype html>
<title>API Doctor - Live Auditor</title>
<body style="font-family: Arial, sans-serif; max-width: 650px; margin: 50px auto; padding: 20px; background: #f8fafc;">
  <div style="background: white; padding: 30px; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.08);">
    <h2>API Doctor — Live API Health & SSL Auditor</h2>
    <p style="color: #555;">Paste any live REST API or website URL below for an instant real-time diagnosis.</p>
    <form method="post" style="display: flex; gap: 10px;">
      <input name="url" placeholder="e.g. https://github.com" style="flex: 1; padding: 12px; border: 1px solid #ccc; border-radius: 6px;" required>
      <button type="submit" style="padding: 12px 20px; background: #2563eb; color: white; border: none; border-radius: 6px; cursor: pointer; font-weight: bold;">Diagnose API</button>
    </form>
    {% if result %}
      <div style="margin-top: 25px; padding: 20px; border-left: 6px solid {{ '#16a34a' if result.score >= 80 else '#eab308' if result.score >= 50 else '#dc2626' }}; background: #f1f5f9; border-radius: 6px;">
        <h3 style="margin-top: 0;">Health Score: {{ result.score }} / 100</h3>
        <p><b>Target URL:</b> {{ result.url }}</p>
        <p><b>HTTP Status Code:</b> {{ result.status }}</p>
        <p><b>Response Latency:</b> {{ result.latency }} ms</p>
        <p><b>SSL Certificate Expiry:</b> {{ result.ssl }} days remaining</p>
      </div>
    {% endif %}
  </div>
</body>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    if request.method == "POST":
        url = request.form["url"].strip()
        if not url.startswith("http"):
            url = "https://" + url
        start = time.time()
        try:
            r = requests.get(url, timeout=10)
            latency = round((time.time() - start) * 1000)
            status = r.status_code
        except Exception:
            latency, status = 0, 0
        ssl_days = get_ssl_days_left(url)
        score = calculate_health_score(status, latency, ssl_days)
        result = {"url": url, "status": status, "latency": latency, "ssl": ssl_days, "score": score}
    return render_template_string(HTML, result=result)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
