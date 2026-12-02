"""Run a bounded Actor job and read its dataset using the Python standard library."""
import json
import os
import time
from urllib.parse import quote
from urllib.request import Request, urlopen


def run_actor(actor, actor_input, *, limit=100):
    api_base = "https://api.apify.com/v2"
    credential = os.environ.get("APIFY_TOKEN")
    if not credential:
        raise ValueError("Set APIFY_TOKEN before running this example.")

    def request(path, body=None):
        headers = {"Authorization": f"Bearer {credential}"}
        data = None
        if body is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(body).encode("utf-8")
        with urlopen(Request(api_base + path, data=data, headers=headers), timeout=30) as response:
            return json.load(response)

    alias = quote(actor.replace("/", "~"), safe="~")
    run = request(f"/acts/{alias}/runs?timeout=300&maxTotalChargeUsd=0.10", actor_input)["data"]
    run_id = quote(run["id"], safe="")
    deadline = time.monotonic() + 360
    while run["status"] in {"READY", "RUNNING", "TIMING-OUT", "ABORTING"}:
        if time.monotonic() >= deadline:
            raise TimeoutError("Polling timed out; check the run in Apify Console.")
        time.sleep(3)
        run = request(f"/actor-runs/{run_id}")["data"]
    if run["status"] != "SUCCEEDED" or not run.get("defaultDatasetId"):
        raise RuntimeError(f"Actor run ended with {run['status']}")
    dataset = quote(run["defaultDatasetId"], safe="")
    rows = request(f"/datasets/{dataset}/items?format=json&limit={limit}")
    if not isinstance(rows, list):
        raise RuntimeError("Expected a dataset array")
    return rows
