"""Final model (v2) for the website: XLM-R large, 512 tokens, trained with PFNC (PF_SHARE 0.1).

Used by model_adapter.py when MODEL_BACKEND=transformer. The page gets the SAME JSON answer as in stub and LR modes.

    import transformer_backend
    transformer_backend.load()          # once, when the server starts (about 10-30 s)
    transformer_backend.core(clean)     # model part of the answer (model_adapter adds language and warnings)

Settings (environment variables, all optional):
    V2_MODEL_DIR   folder with the unzipped final_v2_xlmr_large_512_pfnc files
                   (config.json, model.safetensors, tokenizer files). Default: ./models/final_v2_xlmr_large_512_pfnc
    V2_DEVICE      "cuda" or "cpu". Default: cuda if available.

Model facts (from the notebook, cells V2F and Z-v2, Dec 3 2026):
    labels 1 = fake, 0 = real; cut-off 0.5; max 512 tokens; text cleaned with text_utils.clean_input.
Explanation: gradient x input on the word embeddings (one extra backward pass), with sub-word pieces
joined back into whole words. weight > 0 pushes toward FAKE, < 0 toward REAL, scaled so the largest |weight| = 1.
"""
import os
import re
import threading
import time
from collections import defaultdict

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from text_utils import clean_input, detect_language

MODEL_VERSION = "v2-xlmr-large-512-pfnc"
EXPLAIN_METHOD = "gradient_x_input"
MAX_TOKENS = 512
CUTOFF = 0.5
TOP_K = 15
SHORT_WORDS = 20            # fewer words than this -> "Very short text" warning
MAX_CHARS = 200_000         # same limit as the .txt upload (about 200 KB)

WARN_TAGLISH = "Mixed language detected"
WARN_SHORT = "Very short text"
WARN_TRUNCATED = ("Long text: the model read only the first {n} words. "
                  "The rest of the article did not affect the result.")
# Real numbers from the report-only check of the final v2 model (Dec 3 2026, real articles called real):
# GMA 0.900, Pilipino Mirror 0.152, Rappler 0.921.
WARN_TABLOID = ("Known weakness: this model often marks REAL Filipino tabloid-style news as fake. "
                "In our check it called only 15% of real Pilipino Mirror articles real "
                "(GMA 90%, Rappler 92%). Treat a FAKE result on Filipino news with extra caution.")

_WORD = re.compile(r"[^\W\d_]+(?:['\-][^\W\d_]+)*")   # whole words with letters (incl. n with tilde), no numbers

_model = None
_tok = None
_device = None
_lock = threading.Lock()     # one request at a time on the GPU (Flask may run threads)


def _default_dir():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "models", "final_v2_xlmr_large_512_pfnc")


def load(model_dir=None, device=None):
    """Load the tokenizer and model ONCE. Safe to call again (does nothing the second time)."""
    global _model, _tok, _device
    if _model is not None:
        return
    model_dir = model_dir or os.environ.get("V2_MODEL_DIR") or _default_dir()
    if not os.path.isfile(os.path.join(model_dir, "config.json")):
        raise FileNotFoundError(f"No config.json in {model_dir}. Unzip final_v2_xlmr_large_512_pfnc.zip there "
                                f"or set V2_MODEL_DIR.")
    device = device or os.environ.get("V2_DEVICE") or ("cuda" if torch.cuda.is_available() else "cpu")
    _tok = AutoTokenizer.from_pretrained(model_dir)
    if not _tok.is_fast:
        raise RuntimeError("A fast tokenizer is needed (tokenizer.json missing?) to join word pieces.")
    model = AutoModelForSequenceClassification.from_pretrained(model_dir)
    # The files were saved in fp16. GPU: keep fp16 (about 1.1 GB, fits the 4 GB RTX 3050). CPU: fp32 (fp16 is slow/unsupported).
    model = model.half() if device == "cuda" else model.float()
    model.to(device).eval()
    for p in model.parameters():
        p.requires_grad_(False)          # we only need gradients for the input embeddings
    _model, _device = model, device
    predict("Warm-up sentence so the first real request is not slow.")


def model_version():
    return MODEL_VERSION


def _words_with_spans(text):
    return [(m.start(), m.end(), m.group(0)) for m in _WORD.finditer(text)]


def _explain(text, offsets, token_scores):
    """Join token scores into whole words (by character position), then sum the same word across the text."""
    words = _words_with_spans(text)
    per_word = defaultdict(float)
    display = {}
    wi = 0
    for (s, e), score in zip(offsets, token_scores):
        if e <= s:                        # special tokens <s>, </s> have empty offsets
            continue
        while wi < len(words) and words[wi][1] <= s:
            wi += 1
        j = wi
        while j < len(words) and words[j][0] < e:    # token overlaps word j
            key = words[j][2].lower()
            per_word[key] += score
            display.setdefault(key, words[j][2])
            j += 1
    if not per_word:
        return []
    top = sorted(per_word.items(), key=lambda kv: abs(kv[1]), reverse=True)[:TOP_K]
    biggest = max(abs(v) for _, v in top) or 1.0
    return [{"word": display[k], "weight": round(v / biggest, 4)} for k, v in top if v != 0]


def core(clean):
    """Model part only, on already-cleaned text: label, p_fake, top_words, explain_method, extra_warnings.
    model_adapter.py adds language and the shared warnings (Taglish, short text)."""
    if _model is None:
        load()
    enc = _tok(clean, truncation=True, max_length=MAX_TOKENS, return_offsets_mapping=True, return_tensors="pt")
    offsets = enc.pop("offset_mapping")[0].tolist()
    n_total = len(_tok(clean, add_special_tokens=True, truncation=False)["input_ids"])
    ids = enc["input_ids"].to(_device)
    mask = enc["attention_mask"].to(_device)

    with _lock:
        emb = _model.get_input_embeddings()(ids).detach().requires_grad_(True)
        logits = _model(inputs_embeds=emb, attention_mask=mask).logits.float()[0]
        p_fake = float(torch.softmax(logits.detach(), -1)[1])
        # Explain the decision margin: fake logit minus real logit. Positive gradient x input = pushes toward FAKE.
        (logits[1] - logits[0]).backward()
        scores = (emb.grad.float() * emb.detach().float()).sum(-1)[0].tolist()

    extra = []
    if n_total > MAX_TOKENS:
        last_char = max(e for s, e in offsets)
        extra.append(WARN_TRUNCATED.format(n=len(clean[:last_char].split())))
    return {
        "label": "fake" if p_fake >= CUTOFF else "real",
        "p_fake": round(p_fake, 4),
        "top_words": _explain(clean, offsets, scores),
        "explain_method": EXPLAIN_METHOD,
        "extra_warnings": extra,
    }


def predict(text):
    """Stand-alone version of the full /predict answer (used by check_v2_backend.py).
    Raises ValueError for empty or too-long text."""
    t0 = time.perf_counter()
    if text is None or not str(text).strip():
        raise ValueError("Please paste an article or headline first.")
    if len(text) > MAX_CHARS:
        raise ValueError("The text is too long (limit about 200 KB).")
    clean = clean_input(text)
    if not clean:
        raise ValueError("The text has no readable words after removing links and handles.")
    language = detect_language(clean)
    out = core(clean)
    warnings = []
    if language == "Taglish":
        warnings.append(WARN_TAGLISH)
    if language in ("Filipino", "Taglish"):
        warnings.append(WARN_TABLOID)
    if len(clean.split()) < SHORT_WORDS:
        warnings.append(WARN_SHORT)
    warnings += out.pop("extra_warnings")
    return {"label": out["label"], "p_fake": out["p_fake"], "language": language, "top_words": out["top_words"],
            "explain_method": out["explain_method"], "model_version": MODEL_VERSION,
            "time_ms": round((time.perf_counter() - t0) * 1000, 1), "warnings": warnings}
