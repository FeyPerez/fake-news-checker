"""
app.py  (the Flask "kitchen")
Routes only call predict(text) from model_adapter.py.
Run:  python app.py     then open http://127.0.0.1:5000
"""
import os
import time

from flask import Flask, jsonify, render_template, request

import model_adapter

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024   # reject requests over 1 MB
MAX_CHARS = 200_000                              # about 200 KB of text


def error(message, status=400):
    return jsonify({"error": message}), status


# ---- pages ----
@app.get("/")
def home():
    return render_template("index.html")


@app.get("/data-cleaning")
def data_cleaning():
    return render_template("data-cleaning.html")


@app.get("/evaluation")
def evaluation():
    return render_template("evaluation.html")


@app.get("/how-it-works")
def how_it_works():
    return render_template("how-it-works.html")


# ---- the two doors ----
@app.post("/predict")
def predict_route():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return error('Send JSON like {"text": "..."}.')
    text = data.get("text")
    if not isinstance(text, str) or not text.strip():
        return error("Please enter some text.")
    if len(text) > MAX_CHARS:
        return error("That text is too long. The limit is about 200 KB.")

    start = time.perf_counter()
    result = model_adapter.predict(text)
    result["time_ms"] = round((time.perf_counter() - start) * 1000, 1)
    return jsonify(result)


@app.get("/health")
def health():
    return jsonify({"status": "ok", "model_version": model_adapter.MODEL_VERSION})


@app.errorhandler(413)
def too_big(_e):
    return error("That request is too large.", 413)


if __name__ == "__main__":
    # Normal use: only this computer can open the site.
    # To test from a phone on the same Wi-Fi, set HOST=0.0.0.0 first (debug mode turns off).
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", 5000))
    # The reloader (part of debug mode) starts the app twice. With the transformer that would load the 1.1 GB model twice.
    app.run(host=host, port=port, debug=(host == "127.0.0.1"),
            use_reloader=model_adapter.BACKEND != "transformer")
