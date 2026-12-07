"""HTTP interface for the job feed."""
import json
import os
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

from .feed import load, search


def json_response(start_response, status, data, headers=()):
    body = json.dumps(data).encode("utf-8")
    start_response(status, [
        ("Content-Type", "application/json"),
        ("Content-Length", str(len(body))),
        *headers,
    ])
    return [body]


def app(environ, start_response):
    if environ["PATH_INFO"] != "/jobs":
        return json_response(start_response, "404 Not Found", {"error": "Not found"})
    if environ["REQUEST_METHOD"] != "GET":
        return json_response(
            start_response, "405 Method Not Allowed",
            {"error": "Use GET for /jobs"}, [("Allow", "GET")],
        )

    params = parse_qs(environ["QUERY_STRING"], keep_blank_values=True)
    fresher_only = params.get("fresher_only", ["true"])[-1].strip().casefold()
    if fresher_only not in {"true", "false"}:
        return json_response(
            start_response, "400 Bad Request",
            {"error": "fresher_only must be true or false"},
        )

    jobs = search(
        load(),
        city=params.get("city", [None])[-1],
        role_contains=params.get("q", [None])[-1],
        fresher_only=fresher_only == "true",
    )
    return json_response(start_response, "200 OK", jobs)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    with make_server("0.0.0.0", port, app) as server:
        print(f"Job feed listening on port {port}", flush=True)
        server.serve_forever()
