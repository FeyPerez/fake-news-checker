"""
test_api.py  (Part W6, testing)
Runs every text in tests/test_texts.csv through the real Flask app and checks:
  - the answer has the agreed JSON shape
  - the language and warnings match what we EXPECTED (not the label we hoped for)
  - the error cases return HTTP 400 with {"error": "..."}
Run:   python test_api.py
"""
import csv
import os
import sys

import app as website

REQUIRED = {"label", "p_fake", "language", "top_words", "explain_method",
            "model_version", "time_ms", "warnings"}
client = website.app.test_client()
failures = 0


def check(name, ok, detail=""):
    global failures
    print(("PASS  " if ok else "FAIL  ") + name + (("  " + detail) if detail and not ok else ""))
    if not ok:
        failures += 1


# ---- the 20 test texts ----
path = os.path.join("tests", "test_texts.csv")
with open(path, encoding="utf-8") as f:
    for row in csv.DictReader(f):
        res = client.post("/predict", json={"text": row["text"]})
        data = res.get_json()
        if res.status_code != 200:
            check(row["id"], False, "HTTP %s %s" % (res.status_code, data))
            continue
        shape_ok = REQUIRED <= set(data) and data["label"] in ("fake", "real") \
            and 0.0 <= data["p_fake"] <= 1.0 and len(data["top_words"]) <= 15
        # Model-limit notes (final model only) are not part of the expected input warnings
        warn = "; ".join(w for w in data["warnings"]
                         if not w.startswith(("Known weakness:", "Long text:", "Short Filipino or Taglish text:")))
        ok = shape_ok and data["language"] == row["expected_language"] and warn == row["expected_warnings"]
        check(row["id"], ok, "got language=%s warnings=%r (expected %s, %r)" % (
            data.get("language"), warn, row["expected_language"], row["expected_warnings"]))

# ---- error cases ----
for name, body in [("empty text", {"text": ""}), ("spaces only", {"text": "   "}),
                   ("missing text", {}), ("text is a number", {"text": 5}),
                   ("too long", {"text": "a " * 150000})]:
    res = client.post("/predict", json=body)
    check("error: " + name, res.status_code == 400 and "error" in (res.get_json() or {}))
res = client.post("/predict", data="not json", content_type="text/plain")
check("error: not JSON", res.status_code == 400 and "error" in (res.get_json() or {}))

# ---- health and pages ----
res = client.get("/health")
check("GET /health", res.status_code == 200 and res.get_json().get("status") == "ok"
      and "model_version" in res.get_json())
for url in ["/", "/data-cleaning", "/evaluation", "/how-it-works"]:
    check("page " + url, client.get(url).status_code == 200)

print("\n%s failure(s)." % failures)
sys.exit(1 if failures else 0)
