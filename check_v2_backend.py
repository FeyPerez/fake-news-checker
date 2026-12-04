"""Run once on the laptop (VS Code .venv) BEFORE wiring the model into Flask.
    python check_v2_backend.py "C:\\path\\to\\final_v2_xlmr_large_512_pfnc"
Checks: the model loads, GPU or CPU, memory, the website answer = the notebook's hf_proba answer, speed.
The three sample texts are made up for this check (not from any dataset or locked test set)."""
import json, sys, time, torch
import transformer_backend as tb

model_dir = sys.argv[1] if len(sys.argv) > 1 else None
t0 = time.perf_counter(); tb.load(model_dir)
print(f"loaded on {tb._device} in {time.perf_counter() - t0:.1f} s, model {tb.MODEL_VERSION}")
if tb._device == "cuda":
    print(f"GPU: {torch.cuda.get_device_name(0)}, memory used {torch.cuda.memory_allocated() / 1e9:.2f} GB")

SAMPLES = {
    "English": "The city council approved the new budget on Tuesday after a long debate. The mayor said the money "
               "will go to road repairs and two new health centers, and the work will start next year.",
    "Filipino": "Ayon sa pahayag ng lokal na pamahalaan, magsisimula sa susunod na linggo ang pagpapaayos ng mga kalsada "
                "sa bayan. Sinabi ng alkalde na may sapat na pondo para dito at hindi ito magdudulot ng dagdag na buwis.",
    "Taglish": "Grabe, viral ngayon yung post na nagsasabing free na daw ang tuition sa lahat ng schools starting next "
               "month. Pero according sa DepEd, wala pang official announcement tungkol dito.",
}
for lang, text in SAMPLES.items():
    r = tb.predict(text)
    # Same probability the notebook's hf_proba gives (input_ids, no gradients)?
    enc = tb._tok(tb.clean_input(text), truncation=True, max_length=512, return_tensors="pt").to(tb._device)
    with torch.no_grad():
        p_nb = float(torch.softmax(tb._model(**enc).logits.float(), -1)[0, 1])
    print(f"\n[{lang} sample] same as notebook: {abs(p_nb - r['p_fake']) < 0.01} ({p_nb:.4f} vs {r['p_fake']})")
    print(json.dumps(r, ensure_ascii=False, indent=1))

times = []
for _ in range(10):
    for text in SAMPLES.values():
        times.append(tb.predict(text)["time_ms"])
print(f"\nspeed: mean {sum(times) / len(times):.0f} ms, max {max(times):.0f} ms per article (goal: under 1000 ms)")
if tb._device == "cuda":
    print(f"peak GPU memory {torch.cuda.max_memory_allocated() / 1e9:.2f} GB")
