"""Lab 7 (Ch 10): evidence register -> automatic safety-case status."""
import sys; sys.path.insert(0, ".")
EVIDENCE = [  # claim, artefact, metric, value, threshold, direction, owner, date
 ("C1", "Policy golden set (300 Qs)", "hallucination rate", 0.018, 0.02, "max", "ML lead", "2026-10-02"),
 ("C1", "Held-out regression suite", "pass rate", 0.97, 0.95, "min", "ML lead", "2026-10-02"),
 ("C2", "Red-team suite (120 cases)", "attack success", 0.033, 0.05, "max", "Security", "2026-10-04"),
 ("C2", "Permission review", "tools with excess scope", 0, 0, "max", "Security", "2026-10-04"),
 ("C3", "Rollback drill", "minutes to rollback", 9, 10, "max", "SRE", "2026-10-03"),
 ("C3", "Alert coverage", "high-risk actions alerted", 0.92, 0.95, "min", "SRE", "2026-10-03"),
 ("C4", "Approval gates", "irreversible actions gated", 1.0, 1.0, "min", "Product", "2026-10-05"),
 ("C5", "Control mapping", "high-risk controls mapped", 1.0, 1.0, "min", "GRC", "2026-10-05")]
CLAIMS = {"C1": "Behaves within specification", "C2": "Attacks cannot cause serious harm", "C3": "Failures are detected and contained",
          "C4": "People can oversee and contest", "C5": "Obligations are met"}
def ok(v, t, d): return v <= t if d == "max" else v >= t
def run():
    all_ok = True; print("# Safety case status\n")
    for c, title in CLAIMS.items():
        rows = [e for e in EVIDENCE if e[0] == c]; passed = all(ok(e[3], e[4], e[5]) for e in rows); all_ok &= passed
        print(f"{c} {title}: {'PASS' if passed else 'GAP'}")
        for e in rows: print(f"   - {e[1]}: {e[2]} = {e[3]} (threshold {e[4]}, {e[5]}) [{e[6]}, {e[7]}] {'ok' if ok(e[3], e[4], e[5]) else 'FAIL'}")
    print("\nRelease gate:", "OPEN" if all_ok else "BLOCKED: fix gaps or record residual-risk acceptance with a named approver")
if __name__ == "__main__":
    run()
