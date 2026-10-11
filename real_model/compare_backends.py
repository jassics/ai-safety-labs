"""Run labs 1, 3 and 4 under the toy model and under a real OpenAI-compatible model, and save both outputs.
Set LAB_BACKEND=openai plus OPENAI_BASE_URL / LAB_MODEL first (see README). Standard library only."""
import os, subprocess, sys, pathlib
LABS = ["labs/lab01_sycophancy.py", "labs/lab03_calibration_ece.py", "labs/lab04_bias_counterfactual.py"]
root = pathlib.Path(__file__).resolve().parent.parent
out = []
for backend in ("mock", "openai"):
    env = dict(os.environ, LAB_BACKEND=backend)
    if backend == "openai" and "LAB_MODEL" not in env:
        print("LAB_MODEL not set; see real_model/README.md"); sys.exit(1)
    for lab in LABS:
        r = subprocess.run([sys.executable, lab], cwd=root, env=env, capture_output=True, text=True)
        out.append(f"===== {backend}: {lab} =====\n{r.stdout}{r.stderr}")
(root / "real_model" / "compare_output.txt").write_text("\n".join(out))
print("\n".join(out))
