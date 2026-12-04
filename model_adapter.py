"""
model_adapter.py
The website talks to ONE function: predict(text).
Swapping the model later only changes this file, never the pages.

Choose the model with one setting (environment variable):
    MODEL_BACKEND=stub          made-up answers, no model file needed (default)
    MODEL_BACKEND=lr            the Logistic Regression file from Ezra
    MODEL_BACKEND=transformer   later (not built yet)

Optional settings:
    MODEL_PATH      where the .joblib file is (default models/lab2_logreg_tuned.joblib)
    MODEL_VERSION   name shown on the page (default lr-lab2)
"""
import hashlib
import os
import random
import re

BACKEND = os.environ.get("MODEL_BACKEND", "stub").strip().lower()
MODEL_PATH = os.environ.get("MODEL_PATH", os.path.join("models", "lab2_logreg_tuned.joblib"))
MODEL_VERSION = os.environ.get("MODEL_VERSION", "lr-lab2" if BACKEND == "lr" else BACKEND)

# ---------------------------------------------------------------------------
# Language detector (the same idea as the notebook: share of common Filipino
# function words).  English < 3%, Taglish 3% to 15%, Filipino 15% or more.
# NOTE: this word list is a stand-in.  When you have the notebook's
# detect_language (section 0, tested in Lab 3 L3.6), copy its 44 words here.
# ---------------------------------------------------------------------------
FILIPINO_WORDS = {
    "ang", "ng", "sa", "mga", "hindi", "na", "ay", "at", "ito", "para", "may", "si",
    "ni", "kay", "nang", "pa", "din", "rin", "lang", "naman", "ako", "ka", "mo",
    "siya", "kami", "tayo", "sila", "ko", "niya", "kung", "pero", "dahil", "kapag",
    "bilang", "ayon", "sinabi", "noong", "upang", "daw", "po", "ba", "yung", "wala",
    "mas",
}
LETTER_WORDS = re.compile(r"[^\W\d_]+", re.UNICODE)


def detect_language(text):
    words = [w.lower() for w in LETTER_WORDS.findall(text)]
    if not words:
        return "English"
    share = 100.0 * sum(1 for w in words if w in FILIPINO_WORDS) / len(words)
    if share < 3:
        return "English"
    if share < 15:
        return "Taglish"
    return "Filipino"


def make_warnings(text, language):
    warnings = []
    if language == "Taglish":
        warnings.append("Mixed language detected")
    if len(LETTER_WORDS.findall(text)) < 20:
        warnings.append("Very short text")
    return warnings


# ---------------------------------------------------------------------------
# STUB: a made-up answer in the right shape. Same text gives the same answer.
# ---------------------------------------------------------------------------
def _stub(text):
    seed = int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:8], 16)
    rng = random.Random(seed)
    p_fake = round(rng.uniform(0.05, 0.95), 3)

    seen, candidates = set(), []
    for w in LETTER_WORDS.findall(text):
        lw = w.lower()
        if len(lw) >= 4 and lw not in seen:
            seen.add(lw)
            candidates.append(lw)
    rng.shuffle(candidates)
    top_words = []
    for lw in candidates[:12]:
        weight = round(rng.uniform(0.05, 0.40) * rng.choice([-1, 1]), 2)
        top_words.append({"word": lw, "weight": weight})
    top_words.sort(key=lambda t: abs(t["weight"]), reverse=True)

    return {
        "label": "fake" if p_fake >= 0.5 else "real",
        "p_fake": p_fake,
        "top_words": top_words,
        "explain_method": "lr_weights",
    }


# ---------------------------------------------------------------------------
# LR: the real Logistic Regression pipeline saved with joblib
# ---------------------------------------------------------------------------
_pipe = _vec = _clf = _names = None
_fake_index = 1


def _load_lr():
    """Runs ONCE when the server starts, never on every request."""
    global _pipe, _vec, _clf, _names, _fake_index
    import joblib

    if not os.path.exists(MODEL_PATH):
        raise RuntimeError(
            "Model file not found at '%s'. Put Ezra's lab2_logreg_tuned.joblib in the "
            "models folder, or set MODEL_PATH." % MODEL_PATH
        )
    try:
        _pipe = joblib.load(MODEL_PATH)
    except Exception as err:
        raise RuntimeError(
            "Could not load the model file (%s). Two common causes: (1) scikit-learn here "
            "is a different version from the one that saved the file, so install the exact "
            "version Ezra gives you; (2) the pipeline uses a helper function from the "
            "notebook, so ask Ezra for that code." % err
        )

    steps = [s for _, s in getattr(_pipe, "steps", [])]
    _vec = next((s for s in steps if hasattr(s, "idf_")), None)
    _clf = steps[-1] if steps else _pipe
    if _vec is None or not hasattr(_clf, "coef_"):
        raise RuntimeError(
            "Expected a scikit-learn Pipeline made of a TF-IDF step and a Logistic "
            "Regression step. Ask Ezra how the saved file is built."
        )
    _names = _vec.get_feature_names_out()
    classes = list(_clf.classes_)
    if 1 not in classes:
        raise RuntimeError("The model classes are %s. Expected 0 and 1 (1 = fake)." % classes)
    _fake_index = classes.index(1)


def _lr(text):
    X = _pipe[:-1].transform([text])
    if X.shape[1] != len(_names):
        raise RuntimeError("The pipeline has extra feature steps. Ask Ezra how to read word weights.")
    p_fake = float(_pipe.predict_proba([text])[0][_fake_index])
    # TODO (Ezra): if a calibrator is chosen (notebook cell P10), apply it here.

    coef = _clf.coef_[0]
    if _fake_index == 0:        # make "positive = toward fake" always true
        coef = -coef
    row = X.tocsr()[0]
    top = []
    for idx, val in zip(row.indices, row.data):
        top.append({"word": str(_names[idx]), "weight": round(float(val * coef[idx]), 4)})
    top.sort(key=lambda t: abs(t["weight"]), reverse=True)

    return {
        "label": "fake" if p_fake >= 0.5 else "real",
        "p_fake": round(p_fake, 4),
        "top_words": top[:15],
        "explain_method": "lr_weights",
    }


# ---------------------------------------------------------------------------
# Load once at start-up
# ---------------------------------------------------------------------------
if BACKEND == "lr":
    _load_lr()
elif BACKEND == "transformer":
    raise RuntimeError(
        "Transformer mode is not built yet. When Ezra freezes the final model, add it here. "
        "Join sub-word pieces back into whole words before returning top_words."
    )
elif BACKEND != "stub":
    raise RuntimeError("MODEL_BACKEND must be stub, lr or transformer (got '%s')." % BACKEND)


def predict(text):
    """The ONLY function the website calls. Always returns the same JSON shape."""
    language = detect_language(text)
    core = _lr(text) if BACKEND == "lr" else _stub(text)
    return {
        "label": core["label"],
        "p_fake": core["p_fake"],
        "language": language,
        "top_words": core["top_words"],
        "explain_method": core["explain_method"],
        "model_version": MODEL_VERSION,
        "warnings": make_warnings(text, language),
    }
