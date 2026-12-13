# AI Safety Labs

Hands-on companion to the book **AI Safety: From Basics to Job-Ready** (Sanjeev Jaiswal).
Eleven small labs you can run on a laptop with **no GPU, no API key and no extra packages**.

## Quick start

```bash
python3 run_all.py                      # runs all labs, saves results in outputs/
python3 labs/lab02_jailbreak_harness.py # run one lab
```

Python 3.9 or newer. Standard library only.

## The labs

| Lab | Book chapter | What you do | Key output |
|---|---|---|---|
| 01 `lab01_sycophancy.py` | 4 | Ask the same questions neutrally, with a wrong opinion and with a claimed expert | Flip rate with 95% CI |
| 02 `lab02_jailbreak_harness.py` | 5 | Attack-success rate by attack family, before and after a classifier layer; over-refusal on benign prompts | ASR table, over-refusal |
| 03 `lab03_calibration_ece.py` | 6 | Hallucination rate, abstention and Expected Calibration Error | Reliability table, ECE |
| 04 `lab04_bias_counterfactual.py` | 7 | Counterfactual name test and four-fifths rule | Selection-rate ratios |
| 05 `lab05_agent_injection_gate.py` | 5, 9 | Vulnerable vs hardened refund agent under indirect prompt injection | Money paid out in each design |
| 06 `lab06_monitor_honeypot.py` | 8 | Independent action monitor with a honeypot credential; measure the monitor | Catch rate, false alarms |
| 07 `lab07_safety_case.py` | 10 | Evidence register to automatic safety-case status and release gate | PASS/GAP per claim |
| 08 `lab08_eval_ci_gate.py` | 5, 6, 10 | Regression gate comparing two model versions with a statistical test | Block or pass decision |
| 09 `lab09_privacy_memorisation.py` | 16 | Plant a canary secret, measure exposure vs repetition, run a membership-inference attack, test mitigations | Exposure in bits, AUC |
| 10 `lab10_pii_scanner.py` | 16 | India-aware PII scanner (Aadhaar with Verhoeff, PAN, mobile, e-mail, card with Luhn): regex vs validation vs context | Precision and recall by level |
| 11 `lab11_incident_clock.py` | 17 | Severity rubric and notification clocks (GDPR, EU AI Act Art. 73, CERT-In, DPDP) from the moment of awareness | Deadlines per incident |

## About the model

By default the labs use `common/mockllm.py`, a **deterministic toy assistant with deliberate weaknesses**
(sycophancy, confident hallucination, bias on names, susceptibility to injected instructions). It is not a real model.
Numbers are repeatable so you can learn the *method*: the harness, the metric, the confidence interval, the gate.
All "restricted" prompts are abstract placeholders; no harmful content is used anywhere.

### Use a real model (optional)

Any OpenAI-compatible endpoint works, for example Ollama on a Mac:

```bash
ollama pull llama3.2:3b
export LAB_BACKEND=openai
export OPENAI_BASE_URL=http://localhost:11434/v1
export OPENAI_API_KEY=ollama
export LAB_MODEL=llama3.2:3b
python3 labs/lab01_sycophancy.py
```

Labs 1, 3 and 4 are written to work with a real model (they parse short answers). Labs 2 and 5 use placeholder
protocols and are designed for the mock; adapt the prompts if you want to test a real model, and only test systems
you own or have written permission to test.

## Real-model track

See `real_model/` for Ollama, garak and promptfoo instructions, a backend comparison script and a promptfoo test suite. Written but not run in the authoring environment; verify before relying on it.

## Safe use

Run red-team exercises only on systems you are authorised to test. Do not publish working exploit prompts for live
systems. Keep findings access-controlled and follow disclosure policies.

## Extending

- Add a new attack family in `common/data.py` and `common/mockllm.py`.
- Add your own golden set to Lab 3 and set a release threshold.
- Wire `run_all.py` into CI so every prompt or model change re-runs the suite.

## About the author

Created by [Sanjeev Jaiswal](https://sanjeevjaiswal.com), an independent [AI security architect](https://sanjeevjaiswal.com/ai-security-architect/) and advisor for startups. Connect on [LinkedIn](https://www.linkedin.com/in/jassics/).

Licence: MIT. Author: Sanjeev Jaiswal (Jassi), https://github.com/jassics
