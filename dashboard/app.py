import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from flask import Flask, render_template, request
from analyze_pcap import analyze_single_pcap_for_web

app = Flask(__name__)

# Root path for logs
LOGS_BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'logs'))

@app.route('/')
def index():
    categories = ['ssh', 'http', 'ftp']
    files_by_category = {}

    for category in categories:
        folder = os.path.join(LOGS_BASE, category)
        if os.path.exists(folder):
            files = [f for f in os.listdir(folder) if f.endswith('.pcap')]
            files_by_category[category] = sorted(files)
        else:
            files_by_category[category] = []

    return render_template('index.html', files_by_category=files_by_category)

@app.route('/view/<category>/<filename>')
def view_pcap(category, filename):
    filepath = os.path.join(LOGS_BASE, category, filename)
    if not os.path.exists(filepath):
        return f"[!] File not found: {filepath}", 404

    packets, error = analyze_single_pcap_for_web(filepath)
    return render_template('view.html', packets=packets, error=error, filename=filename, category=category)

if __name__ == '__main__':
    app.run(debug=True)
