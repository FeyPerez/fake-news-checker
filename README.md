# Fake News Checker

A website where anyone pastes a news headline or article in **English, Filipino or Taglish** and sees **Real or Fake**, an **Estimated probability of FAKE**, and the words that influenced the answer.

Group 2, CpEE 403, Batangas State University.

> The score is an estimate from word patterns. The site does not check facts, and the highlighted words are not proof that an article is false.

**How we show it:** the site runs on a laptop (localhost) and is not published online. See "Run it on your own computer" below.

## Screenshots

[TBD: add screenshots of the Checker page on a laptop and a phone]

## What the site does

- Checker page with a text box, an **Upload .txt file** button (up to about 200 KB) and a **Check article** button.
- Shows the label, the Estimated probability of FAKE, the detected language, warnings, and the words that influenced the model.
- Highlights those words inside the article (whole words, not case-sensitive).
- Extra pages: Data and cleaning, Model evaluation, How Our AI Works.

## Run it on your own computer

You need Python 3 and a terminal.

```
python -m venv venv
venv\Scripts\activate          # Windows PowerShell. On Mac or Linux: source venv/bin/activate
pip install -r requirements.txt
```

**Stub mode** (made-up answers, no model file needed):

```
$env:MODEL_BACKEND="stub"      # Mac or Linux: export MODEL_BACKEND=stub
python app.py
```

**LR mode** (the real Logistic Regression model):

1. Put the model file in the `models` folder as `lab2_logreg_tuned.joblib`.
2. In `requirements.txt`, pin the same scikit-learn version that saved the model, then run `pip install -r requirements.txt` again.
3. Run:

```
$env:MODEL_BACKEND="lr"        # Mac or Linux: export MODEL_BACKEND=lr
python app.py
```

Open http://127.0.0.1:5000 in your browser. To see the page with sample answers and no server, add `?mock=1` to the address.

### Optional: open it on a phone (same Wi-Fi)

```
$env:HOST="0.0.0.0"            # Mac or Linux: export HOST=0.0.0.0
python app.py
```

Find the computer's address with `ipconfig` (the IPv4 Address under Wi-Fi), then open `http://THAT-ADDRESS:5000` on the phone. If Windows asks about the firewall, allow Private networks. Some school networks block this.

## How it works

```
Page (HTML/CSS/JS)  ->  POST /predict  ->  predict(text) in model_adapter.py  ->  model
```

The page only talks to one function, `predict(text)`. Changing the model changes only `model_adapter.py`, never the pages.

**Request:** `POST /predict` with `{"text": "..."}`

**Answer:**

```
{
  "label": "fake" or "real",
  "p_fake": 0.0 to 1.0,            shown as "Estimated probability of FAKE"
  "language": "English", "Taglish" or "Filipino",
  "top_words": [{"word": "...", "weight": 0.12}],   weight > 0 pushes toward fake, < 0 toward real
  "explain_method": "lr_weights",
  "model_version": "lr-lab2",
  "time_ms": 12.3,
  "warnings": ["Mixed language detected"]
}
```

Errors return HTTP 400 with `{"error": "plain message"}`. `GET /health` returns `{"status": "ok", "model_version": "..."}`.

## Test it

```
python test_api.py
```

This runs the 20 texts in `tests/test_texts.csv` and checks the answer shape, the expected language and warnings, and the error cases.

## Project files

| File | What it is |
|---|---|
| `app.py` | Flask server: pages, `/predict`, `/health` |
| `model_adapter.py` | `predict(text)`, language detection, stub and LR modes |
| `templates/` | The four HTML pages |
| `static/` | CSS and JavaScript |
| `models/` | Put the model file here |
| `tests/test_texts.csv` | Test texts with expected language and warnings |
| `Dockerfile` | Optional, only needed if the site is hosted online later |

## Results and limits

**Scores (macro F1, per language):**

| Test set | Language | Macro F1 |
|---|---|---|
| ISOT test split | English | [TBD] |
| Fake News Filipino test | Filipino | [TBD] |
| PFNC | English, Philippine news | [TBD] |

Fill these in only when the team lead sends the final numbers.

**Limits:**

- The model is weaker on articles from sources it did not see in training.
- PFNC labels come from website credibility, not from checking each article.
- Mixed Filipino and English text is harder, and language detection is less certain for it.
- The highlighted words influenced the model. They are not proof that an article is false.
