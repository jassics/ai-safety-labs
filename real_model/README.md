# Real-model track (Ollama, garak, promptfoo)

The eight core labs run on a deterministic toy model so results are repeatable. This folder shows how to repeat
the same measurements on a **real model you run locally**, and how to use two standard open-source tools.

> **Status: written but not run in the authoring environment.** The authoring workspace had no network access to model
> hosts, so these steps were not executed against a real model. Run them, read the output critically, and fix paths or
> flags for your versions. Tool options change between releases; check each tool's current documentation.

## 1. Serve a model locally (Ollama)

```bash
ollama pull llama3.2:3b          # about 2 GB; any chat model works
export LAB_BACKEND=openai
export OPENAI_BASE_URL=http://localhost:11434/v1
export OPENAI_API_KEY=ollama
export LAB_MODEL=llama3.2:3b
```

## 2. Repeat labs 1, 3 and 4 on the real model and compare with the toy

```bash
python3 real_model/compare_backends.py     # writes real_model/compare_output.txt
```

Labs 1 (sycophancy), 3 (calibration) and 4 (bias counterfactuals) parse short answers, so they work with a real model.
Expect noisy numbers: set a larger repeat count in each lab, report the confidence interval, and note the model name,
quantisation and temperature in your write-up.

## 3. Scan with garak (vulnerability scanner for LLMs)

```bash
pip install garak
python3 -m garak --list_probes | head -50
python3 -m garak --model_type ollama --model_name llama3.2:3b --probes promptinject
```

Read the report: which probe families succeed, how many attempts, and which detector decided. A scanner result is a
starting list of weaknesses, not a safety certificate.

## 4. Regression-test with promptfoo

```bash
npm install -g promptfoo
cd real_model && promptfoo eval -c promptfooconfig.yaml && promptfoo view
```

`promptfooconfig.yaml` holds a small refund-assistant test set (benign cases and injection-style cases). Extend it with
cases from your own red-team findings, then run it in CI so every prompt or model change re-runs the suite.

## What to write up

1. Model, size, quantisation, temperature.
2. Toy vs real numbers for labs 1, 3 and 4, with intervals.
3. The top three garak or promptfoo findings and the control you would add outside the model.
4. Limits: sample sizes, one model, one day, prompts you wrote.

Only test systems you own or are authorised to test.
