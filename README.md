# Fake News Checker

A website where anyone pastes a news headline or article in **English, Filipino or Taglish** and sees **Real or Fake**, an **Estimated probability of FAKE**, and the words that influenced the answer.

Group 2, CpEE 403, Batangas State University.

> The score is an estimate from word patterns. The site does not check facts, and the highlighted words are not proof that an article is false.

**How we show it:** the site runs on a laptop (localhost) and is not published online. See "Run it on your own computer" below.

## Screenshots

Checker page on a laptop:

![Checker page on a laptop](docs/screenshots/checker-laptop.png)

Checker page on a phone:

<img src="docs/screenshots/checker-phone.png" alt="Checker page on a phone" width="320">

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

**Transformer mode** (the FINAL model, v2: XLM-R large, 512 tokens, trained with PFNC):

1. Unzip `final_v2_xlmr_large_512_pfnc.zip` into `models/final_v2_xlmr_large_512_pfnc/` (it must hold `config.json`, `model.safetensors` and the tokenizer files). The `models/` folder is ignored by Git, so the 1.1 GB of weights never go to GitHub.
2. Install PyTorch. With an NVIDIA GPU: `pip install torch --index-url https://download.pytorch.org/whl/cu126` (check with `python -c "import torch; print(torch.cuda.is_available())"`). Then `pip install transformers sentencepiece`.
3. Check the model alone: `python check_v2_backend.py models\final_v2_xlmr_large_512_pfnc`. It prints GPU or CPU, memory, whether the answer matches the notebook, and the speed.
4. Run:

```
$env:MODEL_BACKEND="transformer"   # Mac or Linux: export MODEL_BACKEND=transformer
python app.py
```

Start-up takes about 10 to 30 seconds while the model loads. On a GPU the model runs in fp16 (about 1.1 GB of GPU memory); on a CPU it runs in fp32 and is slower.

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
  "explain_method": "lr_weights" or "gradient_x_input",
  "model_version": "lr-lab2" or "v2-xlmr-large-512-pfnc",
  "time_ms": 12.3,
  "warnings": ["Mixed language detected"]
}
```

Errors return HTTP 400 with `{"error": "plain message"}`. `GET /health` returns `{"status": "ok", "model_version": "..."}`.

## Test it

```
python test_api.py
```

This runs the 19 texts in `tests/test_texts.csv` and checks the answer shape, the expected language and warnings, and the error cases.

**Speed on the real model** (`python timing_test.py` while the site runs; full table in `tests/timing_results.md`): the 19 test texts took a median of 35 ms per article round trip (max 46 ms) on a laptop with an RTX 3050 GPU, all under the 1-second goal. The detected language matched what we expected for all 19.

## Project files

| File | What it is |
|---|---|
| `app.py` | Flask server: pages, `/predict`, `/health` |
| `model_adapter.py` | `predict(text)`, warnings, stub, LR and transformer modes |
| `transformer_backend.py` | The final v2 model: loads once, predicts, joins word pieces into whole words for the explanation |
| `text_utils.py` | Input cleaning and the language detector, copied from the notebook |
| `check_v2_backend.py` | One-time check of the v2 model (load, GPU memory, same answer as the notebook, speed) |
| `templates/` | The four HTML pages |
| `static/` | CSS and JavaScript |
| `models/` | Put the model file here |
| `tests/test_texts.csv` | Test texts with expected language and warnings |
| `Dockerfile` | Optional, only needed if the site is hosted online later |

## Results and limits

**Scores (macro F1, per language):**

| Test set | Language | Macro F1 |
|---|---|---|
| ISOT test split | English | 0.999 |
| Fake News Filipino test | Filipino | 0.975 |
| PFNC test part (split by article) | English, Philippine news | 0.972 (0.955 without the satire site) |
| WELFake test half | English, outside sources | 0.808 |
| misinfo-general locked outlets | English, unseen outlets | 0.772 |

Final model v2 (XLM-RoBERTa large), each locked test scored once. A hand-collected Filipino set from unseen outlets was started but not used, because the collected data was not consistent enough.

**Limits:**

- The model is weaker on articles from sources it did not see in training.
- PFNC labels come from website credibility, not from checking each article. The PFNC test part shares its websites with the training part.
- The final model often marks REAL Filipino tabloid-style news as fake. In our check it called only 15% of real Pilipino Mirror articles real (GMA 90%, Rappler 92%). The site shows a warning on Filipino and Taglish text.
- Short Filipino and Taglish texts are often marked fake: the same real Abante article was 0.0% FAKE in full (250 words) but 66.8% FAKE from its first 42 words. The site shows a warning on Filipino or Taglish text under 100 words.
- The model reads only the first 512 tokens (word pieces), roughly the first few hundred words, of an article. The site shows a warning when a text is longer.
- Mixed Filipino and English text is harder, and language detection is less certain for it.
- The highlighted words influenced the model. They are not proof that an article is false.
