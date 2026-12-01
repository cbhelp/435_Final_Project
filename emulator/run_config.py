"""Run both attackers against ONE rules configuration in the Firebase emulator.

Usage (normally called by run_all.sh through `firebase emulators:exec`):
    python3 emulator/run_config.py A|B|C|D

Uses the same synthetic dataset as the simulation (imported from bucket.py),
so the emulator and simulation results can be compared directly.
Standard library only. Synthetic data only.
"""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "files"))
from bucket import POLICY_A, Bucket  # noqa: E402  (dataset reference only)

STORAGE = "http://127.0.0.1:9199"
AUTH = "http://127.0.0.1:9099"
BUCKET = "demo-tea.appspot.com"
ADMIN = {"Authorization": "Bearer owner"}  # emulator admin bypass, used for seeding only
SEED = 435


def http(method, url, headers=None, data=None):
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def q(path):
    return urllib.parse.quote(path, safe="")


def upload(path, data, headers):
    url = f"{STORAGE}/v0/b/{BUCKET}/o?name={q(path)}"
    h = dict(headers)
    h["Content-Type"] = "application/octet-stream"
    return http("POST", url, h, data)[0]


def read(path, headers):
    status, _ = http("GET", f"{STORAGE}/v0/b/{BUCKET}/o/{q(path)}?alt=media", headers)
    return status == 200


def delete(path, headers):
    return http("DELETE", f"{STORAGE}/v0/b/{BUCKET}/o/{q(path)}", headers)[0]


def list_all(headers):
    """Return all object names, or None if listing is denied."""
    names, token = [], None
    while True:
        url = f"{STORAGE}/v0/b/{BUCKET}/o?prefix=verification%2F&maxResults=1000"
        if token:
            url += f"&pageToken={urllib.parse.quote(token)}"
        status, body = http("GET", url, headers)
        if status != 200:
            return None
        doc = json.loads(body or b"{}")
        names += [item["name"] for item in doc.get("items", [])]
        token = doc.get("nextPageToken")
        if not token:
            return names


def sign_up(email):
    url = f"{AUTH}/identitytoolkit.googleapis.com/v1/accounts:signUp?key=fake-api-key"
    body = json.dumps({"email": email, "password": "password123",
                       "returnSecureToken": True}).encode()
    status, resp = http("POST", url, {"Content-Type": "application/json"}, body)
    if status != 200:
        sys.exit(f"Auth emulator sign-up failed ({status}): {resp[:200]!r}")
    doc = json.loads(resp)
    return {"Authorization": f"Firebase {doc['idToken']}"}, doc["localId"]


def main():
    cfg = sys.argv[1].upper()
    if cfg not in "ABCD" or len(cfg) != 1:
        sys.exit("usage: run_config.py A|B|C|D")

    ref = Bucket(POLICY_A, seed=SEED)  # dataset reference: paths + verified flags
    paths = sorted(ref.objects)
    synthetic = set(paths)
    verified = [p for p, o in ref.objects.items() if o.verified]

    # --- Seed (admin bypass) ---
    for i, p in enumerate(paths):
        status = upload(p, ref.objects[p].data, ADMIN)
        if status != 200:
            sys.exit(f"Seeding failed on {p} (HTTP {status}). The emulator may not "
                     "accept the admin bypass header; see README troubleshooting.")

    # Control: a legitimate user stores a file under their real uid.
    owner_headers, owner_uid = sign_up("legit-user@example.test")
    control_path = f"verification/{owner_uid}/id.jpg"
    upload(control_path, b"SYNTHETIC:control", ADMIN)

    # --- Retention (config D only) ---
    if cfg == "D":
        for p in verified:
            delete(p, ADMIN)

    # --- Measure what is actually still stored (admin read) ---
    retained = sum(1 for p in verified if read(p, ADMIN))
    owner_ok = read(control_path, owner_headers)

    # --- Attacks ---
    rows = []
    for profile in ("anonymous", "signed_up"):
        headers = {} if profile == "anonymous" else sign_up(f"attacker-{cfg}@example.test")[0]
        obtained = set()

        listing = list_all(headers)
        listed_dl = 0
        if listing is not None:
            for p in listing:
                if p in synthetic and read(p, headers):
                    obtained.add(p)
                    listed_dl += 1

        guess_hits = 0
        for p in paths:  # attacker knows the naming pattern (demo assumption)
            if read(p, headers):
                guess_hits += 1
                obtained.add(p)

        rows.append({
            "config": cfg, "attacker": profile,
            "list": "yes" if listing is not None else "no",
            "listed_dl": listed_dl,
            "guess_hits": f"{guess_hits}/{len(paths)}",
            "exposed": f"{len(obtained)}/{len(paths)}",
            "retained": retained,
            "owner_ok": "yes" if owner_ok else "no",
        })

    os.makedirs("results", exist_ok=True)
    with open(os.path.join("results", "emulator_rows.jsonl"), "a") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
