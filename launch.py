"""One-click launcher: refreshes data if it is stale, then opens StageScope in your browser."""
import http.server, os, socketserver, subprocess, sys, threading, time, webbrowser

BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)
PORT = 8765
DATA = os.path.join(BASE, "data.json")

def need_libs():
    try:
        import pandas, requests, yfinance  # noqa
    except ImportError:
        print("Installing required libraries (one time)...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "yfinance", "pandas", "requests"])

stale = (not os.path.exists(DATA)) or (time.time() - os.path.getmtime(DATA) > 12 * 3600)
if stale:
    need_libs()
    print("Refreshing data, this takes a few minutes...")
    if subprocess.call([sys.executable, os.path.join(BASE, "build_data.py")]) != 0:
        print("Data refresh failed. The page will open with the last data (or demo data).")
else:
    print("data.json is recent, skipping refresh. Delete it to force a refresh.")

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

socketserver.TCPServer.allow_reuse_address = True
with socketserver.TCPServer(("127.0.0.1", PORT), Quiet) as srv:
    url = f"http://127.0.0.1:{PORT}/index.html"
    print(f"StageScope running at {url}\nPress Ctrl+C (or close this window) to stop.")
    threading.Timer(1, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
