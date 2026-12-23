"""Used by start.bat: opens the browser as soon as the app is ready."""

import json
import sys
import time
import urllib.request
import webbrowser

URL = "http://127.0.0.1:5000"
# The app is on this computer, so never go through a college or office proxy.
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def app_is_running():
    try:
        with opener.open(URL + "/api/status", timeout=1) as reply:
            return "ai_ready" in json.load(reply)
    except (OSError, ValueError):
        return False


# With --if-running we look once. Otherwise we wait for up to a minute.
tries = 1 if "--if-running" in sys.argv else 60
for _ in range(tries):
    if app_is_running():
        webbrowser.open(URL)
        sys.exit(0)
    if tries > 1:
        time.sleep(1)
sys.exit(1)
