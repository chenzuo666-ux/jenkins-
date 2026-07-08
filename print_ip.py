from flask import Flask, request, render_template_string
import json
import os
from datetime import datetime

app = Flask(__name__)
DATA_FILE = "ip_records.json"   # 存储 IP 的文件

def load_records():
    """从 JSON 文件加载访问记录"""
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_records(records):
    """将访问记录写入 JSON 文件"""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)

# 前端页面 HTML
frontend_html = """
<!DOCTYPE html>
<html lang="zh">
<head>
    <meta charset="UTF-8">
    <title>IP 展示</title>
    <style>
        body { font-family: Arial; text-align: center; margin-top: 100px; }
        .ip { font-size: 2em; color: #2c3e50; font-weight: bold; }
    </style>
</head>
<body>
    <h1>您的公网 IP 地址</h1>
    <p class="ip">{{ ip }}</p>
    <p>该 IP 已被记录。</p>
</body>
</html>
"""

# 后端页面 HTML
backend_html = """
<!DOCTYPE html>
<html lang="zh">
<head>
    <meta charset="UTF-8">
    <title>后台 IP 记录</title>
    <style>
        body { font-family: Arial; margin: 30px; }
        table { border-collapse: collapse; width: 60%; margin: auto; }
        th, td { border: 1px solid #ccc; padding: 10px; text-align: center; }
        th { background: #f4f4f4; }
    </style>
</head>
<body>
    <h1>已记录的访问 IP</h1>
    {% if records %}
    <table>
        <tr><th>序号</th><th>IP 地址</th><th>访问时间</th></tr>
        {% for r in records %}
        <tr><td>{{ loop.index }}</td><td>{{ r.ip }}</td><td>{{ r.time }}</td></tr>
        {% endfor %}
    </table>
    {% else %}
    <p>暂无记录。</p>
    {% endif %}
</body>
</html>
"""

@app.route("/")
def frontend():
    # 获取客户端真实 IP（支持代理转发）
    ip = request.headers.get("X-Forwarded-For", request.remote_addr)
    if ip:
        ip = ip.split(",")[0].strip()   # 取第一个 IP

    # 加载已有记录，追加新记录，保存
    records = load_records()
    records.append({
        "ip": ip,
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })
    save_records(records)

    return render_template_string(frontend_html, ip=ip)

@app.route("/backend")
def backend():
    records = load_records()
    # 按时间倒序展示，最新的在前
    records = list(reversed(records))
    return render_template_string(backend_html, records=records)

if __name__ == "__main__":
    # 生产环境可设置 debug=False，host='0.0.0.0' 允许外部访问
    app.run(host="0.0.0.0", port=5000, debug=True)
