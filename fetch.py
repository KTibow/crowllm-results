"""Send a request and record everything about it except the API key."""

import datetime
import http.client
import json
import re
import urllib.error
import urllib.request


def fetch(url, key=None, body=None, headers={}):
    """Make a request and return everything about it except the API key."""
    sent_headers = {"Content-Type": "application/json", "User-Agent": "curl/8.5.0", **headers}
    secret_headers = {"Authorization": "Bearer " + key} if key else {}
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(url, data=data, headers={**sent_headers, **secret_headers})

    started_at = datetime.datetime.now(datetime.UTC).isoformat()
    try:
        try:
            response = urllib.request.urlopen(request, timeout=180)
        except urllib.error.HTTPError as error:  # an error page is a response too
            response = error
        status, response_headers, response_body = response.status, dict(response.headers), response.read().decode(errors="replace")
    except (OSError, http.client.HTTPException) as error:  # timed out, or the connection broke
        status, response_headers, response_body = None, {}, repr(error)
    finished_at = datetime.datetime.now(datetime.UTC).isoformat()
    # Some errors repeat the key, or link to its settings page.
    if key:
        response_body = re.sub(re.escape(key) + r"|openrouter\.ai/workspaces/[^\s\"]+", "[removed]", response_body)

    return {
        "url": url,
        "request_headers": sent_headers,
        "request_body": body,
        "started_at": started_at,
        "finished_at": finished_at,
        "status": status,
        "response_headers": response_headers,
        "response_body": response_body,
    }
