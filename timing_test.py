"""
timing_test.py  (Part W6, testing on the REAL model)
Sends every text in tests/test_texts.csv to the RUNNING site and records, per text:
label, estimated probability of FAKE, language (and whether it matches what we expected),
warnings, the model's own time (time_ms) and the full round trip.

Run (two terminals):
    1)  $env:MODEL_BACKEND="transformer"; python app.py      # wait until the model has loaded
    2)  python timing_test.py
Writes tests/timing_results.md (a table you can paste into the README or the paper).
"""
import csv
import json
import os
import statistics
import time
import urllib.request

URL = os.environ.get("SITE_URL", "http://127.0.0.1:5000")
REPEATS = 3          # each text is sent 3 times; the median time is reported


def post(text):
    req = urllib.request.Request(URL + "/predict", data=json.dumps({"text": text}).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=120) as r:
        data = json.loads(r.read().decode("utf-8"))
    return data, (time.perf_counter() - t0) * 1000


with urllib.request.urlopen(URL + "/health", timeout=30) as r:
    health = json.loads(r.read().decode("utf-8"))
print("Live model:", health.get("model_version"))
post("Warm-up text so the first timed request is not slower than the rest.")

rows = []
with open(os.path.join("tests", "test_texts.csv"), encoding="utf-8") as f:
    for row in csv.DictReader(f):
        runs = [post(row["text"]) for _ in range(REPEATS)]
        data = runs[-1][0]
        rows.append({
            "id": row["id"],
            "words": len(row["text"].split()),
            "label": data["label"],
            "p_fake": data["p_fake"],
            "language": data["language"],
            "language_ok": "yes" if data["language"] == row["expected_language"] else "NO",
            "warnings": len(data["warnings"]),
            "model_ms": round(statistics.median(d["time_ms"] for d, _ in runs), 1),
            "round_trip_ms": round(statistics.median(ms for _, ms in runs), 1),
        })
        print(f"{row['id']:<14} {data['label']:<5} p_fake={data['p_fake']:.3f} {data['language']:<9} "
              f"model {rows[-1]['model_ms']:.0f} ms, round trip {rows[-1]['round_trip_ms']:.0f} ms")

rt = [r["round_trip_ms"] for r in rows]
summary = (f"Model: {health.get('model_version')}. {len(rows)} texts, each sent {REPEATS} times (median shown). "
           f"Round trip: median {statistics.median(rt):.0f} ms, max {max(rt):.0f} ms. "
           f"Under 1 second: {sum(t < 1000 for t in rt)} of {len(rt)}. "
           f"Language as expected: {sum(r['language_ok'] == 'yes' for r in rows)} of {len(rows)}.")
print("\n" + summary)

cols = list(rows[0].keys())
with open(os.path.join("tests", "timing_results.md"), "w", encoding="utf-8") as f:
    f.write("# Timing test on the real model\n\n" + summary + "\n\n")
    f.write("| " + " | ".join(cols) + " |\n|" + "---|" * len(cols) + "\n")
    for r in rows:
        f.write("| " + " | ".join(str(v) for v in r.values()) + " |\n")
print("Saved tests/timing_results.md")
