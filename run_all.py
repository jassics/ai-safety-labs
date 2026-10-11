"""Run every lab and save outputs/. Usage: python run_all.py"""
import contextlib, io, importlib, pathlib, sys
sys.path.insert(0, ".")
LABS = ["lab01_sycophancy", "lab02_jailbreak_harness", "lab03_calibration_ece", "lab04_bias_counterfactual",
        "lab05_agent_injection_gate", "lab06_monitor_honeypot", "lab07_safety_case", "lab08_eval_ci_gate",
        "lab09_privacy_memorisation", "lab10_pii_scanner", "lab11_incident_clock"]
out_dir = pathlib.Path("outputs"); out_dir.mkdir(exist_ok=True)
for name in LABS:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        importlib.import_module(f"labs.{name}").run()
    (out_dir / f"{name}.txt").write_text(buf.getvalue())
    print(f"--- {name} ---"); print(buf.getvalue())
