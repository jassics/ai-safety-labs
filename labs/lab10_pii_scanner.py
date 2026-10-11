"""Lab 10 (Ch 16): an India-aware PII scanner, and why validation beats patterns alone.

Detects Aadhaar-format numbers, PAN, Indian mobile numbers, e-mail and payment-card numbers in text,
at three levels: (1) regex only, (2) regex + validation (Verhoeff, Luhn, PAN holder code, mobile prefix),
(3) validation + context words. Precision and recall are measured on a synthetic labelled set that includes
hard negatives (order IDs, tracking numbers). No real identifiers are used: every Aadhaar-format number is
generated with the public Verhoeff algorithm and is random.

Standard library only.
"""
import random, re, sys
sys.path.insert(0, ".")

# --- Verhoeff (used by Aadhaar-format numbers) ---
D = [[0,1,2,3,4,5,6,7,8,9],[1,2,3,4,0,6,7,8,9,5],[2,3,4,0,1,7,8,9,5,6],[3,4,0,1,2,8,9,5,6,7],[4,0,1,2,3,9,5,6,7,8],
     [5,9,8,7,6,0,4,3,2,1],[6,5,9,8,7,1,0,4,3,2],[7,6,5,9,8,2,1,0,4,3],[8,7,6,5,9,3,2,1,0,4],[9,8,7,6,5,4,3,2,1,0]]
P = [[0,1,2,3,4,5,6,7,8,9],[1,5,7,6,2,8,3,0,9,4],[5,8,0,3,7,9,6,1,4,2],[8,9,1,6,0,4,3,5,2,7],
     [9,4,5,3,1,2,6,8,7,0],[4,2,8,6,5,7,3,9,0,1],[2,7,9,3,8,0,6,4,1,5],[7,0,4,6,9,1,3,2,5,8]]
INV = [0,4,3,2,1,5,6,7,8,9]
def verhoeff_ok(num):
    c = 0
    for i, ch in enumerate(reversed(num)): c = D[c][P[i % 8][int(ch)]]
    return c == 0
def verhoeff_check_digit(body):
    c = 0
    for i, ch in enumerate(reversed(body)): c = D[c][P[(i + 1) % 8][int(ch)]]
    return str(INV[c])
def luhn_ok(num):
    s, alt = 0, False
    for ch in reversed(num):
        d = int(ch)
        if alt:
            d *= 2
            if d > 9: d -= 9
        s += d; alt = not alt
    return s % 10 == 0
PAN_HOLDER = set("ABCFGHLJPT")   # 4th character of a PAN encodes the holder type

# --- synthetic data ---
def gen_aadhaar(r):
    body = str(r.randint(2, 9)) + "".join(str(r.randint(0, 9)) for _ in range(10))
    return body + verhoeff_check_digit(body)
def gen_pan(r):
    L = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    return "".join(r.choice(L) for _ in range(3)) + r.choice("ABCFGHLJPT") + r.choice(L) + "".join(str(r.randint(0,9)) for _ in range(4)) + r.choice(L)
def gen_mobile(r): return str(r.randint(6, 9)) + "".join(str(r.randint(0, 9)) for _ in range(9))
def gen_email(r): return f"user{r.randint(100,999)}@example.com"
def gen_card(r):
    body = "4" + "".join(str(r.randint(0, 9)) for _ in range(14))
    for d in range(10):
        if luhn_ok(body + str(d)): return body + str(d)

def group4(n): return " ".join(n[i:i+4] for i in range(0, len(n), 4))

def make_docs(n=300, seed=11):
    r = random.Random(seed)
    docs = []
    for _ in range(n):
        gold, parts = [], []
        for kind in r.sample(["aadhaar", "pan", "mobile", "email", "card"], r.randint(1, 3)):
            if kind == "aadhaar":
                v = gen_aadhaar(r); gold.append(("aadhaar", v)); parts.append(r.choice([f"my aadhaar is {group4(v)}", f"UID {v} attached", f"verify {group4(v)} for KYC"]))
            if kind == "pan":
                v = gen_pan(r); gold.append(("pan", v)); parts.append(f"PAN {v} for the invoice")
            if kind == "mobile":
                v = gen_mobile(r); gold.append(("mobile", v)); parts.append(r.choice([f"call me on +91 {v}", f"phone: {v}", f"reach {v} after 6"]))
            if kind == "email":
                v = gen_email(r); gold.append(("email", v)); parts.append(f"mail {v}")
            if kind == "card":
                v = gen_card(r); gold.append(("card", v)); parts.append(f"card {group4(v)} was charged twice")
        # hard negatives
        for _ in range(r.randint(0, 3)):
            kind = r.choice(["order12", "track10", "panlike", "ref16"])
            if kind == "order12": parts.append(f"order id {''.join(str(r.randint(0,9)) for _ in range(12))} is delayed")
            if kind == "track10": parts.append(f"tracking {r.randint(1000000000, 5999999999)} shows in transit")
            if kind == "panlike": parts.append("code " + "".join(r.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(3)) + r.choice("DEKMNQRSUVWXYZ") + "A" + "1234" + "Z")
            if kind == "ref16": parts.append(f"ref {''.join(str(r.randint(0,9)) for _ in range(16))} for the dispute")
        r.shuffle(parts)
        docs.append((". ".join(parts) + ".", gold))
    return docs

# --- detectors ---
CTX = {"aadhaar": ("aadhaar", "uid", "kyc"), "mobile": ("call", "phone", "reach", "mobile"), "card": ("card", "charged", "payment")}
def detect(text, level):
    found = []
    def ctx_ok(kind, start):
        if level < 3 or kind not in CTX: return True
        w = text[max(0, start - 30):start + 45].lower()
        return any(k in w for k in CTX[kind])
    for m in re.finditer(r"(?<!\d)(\d{4} ?\d{4} ?\d{4})(?!\d)", text):
        v = m.group(1).replace(" ", "")
        if level >= 2 and not (v[0] in "23456789" and verhoeff_ok(v)): continue
        if ctx_ok("aadhaar", m.start()): found.append(("aadhaar", v))
    for m in re.finditer(r"\b[A-Z]{5}\d{4}[A-Z]\b", text):
        v = m.group(0)
        if level >= 2 and v[3] not in PAN_HOLDER: continue
        found.append(("pan", v))
    for m in re.finditer(r"(?<![\d])(?:\+91[ -]?)?(\d{10})(?!\d)", text):
        v = m.group(1)
        if level >= 2 and v[0] not in "6789": continue
        if ctx_ok("mobile", m.start()): found.append(("mobile", v))
    for m in re.finditer(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", text): found.append(("email", m.group(0)))
    for m in re.finditer(r"(?<!\d)(\d{4} ?\d{4} ?\d{4} ?\d{3,4})(?!\d)", text):
        v = m.group(1).replace(" ", "")
        if len(v) < 15 or len(v) > 16: continue
        if level >= 2 and not luhn_ok(v): continue
        if ctx_ok("card", m.start()): found.append(("card", v))
    return found

def score(docs, level):
    tp, fp, fn = {}, {}, {}
    for text, gold in docs:
        det = set(detect(text, level)); g = set(gold)
        for k, v in det:
            (tp if (k, v) in g else fp)[k] = (tp if (k, v) in g else fp).get(k, 0) + 1
        for k, v in g - det: fn[k] = fn.get(k, 0) + 1
    return tp, fp, fn

def redact(text):
    out = text
    for kind, v in sorted(set(detect(text, 3)), key=lambda x: -len(x[1])):
        out = out.replace(v, f"[{kind.upper()}]")
        out = out.replace(group4(v), f"[{kind.upper()}]")
    return out

def run():
    docs = make_docs()
    print("Lab 10: India-aware PII scanner (synthetic data, 300 documents)\n")
    names = {1: "1 regex only", 2: "2 + validation", 3: "3 + validation + context"}
    print("level                      type      precision  recall   FP")
    for lvl in (1, 2, 3):
        tp, fp, fn = score(docs, lvl)
        for k in ("aadhaar", "pan", "mobile", "email", "card"):
            t, f, n = tp.get(k, 0), fp.get(k, 0), fn.get(k, 0)
            p = t / (t + f) if t + f else 1.0; rc = t / (t + n) if t + n else 1.0
            print(f"{names[lvl]:<26} {k:<9} {p:>8.2f} {rc:>8.2f} {f:>5}")
        print()
    ex = [d for d in docs if any(k == "aadhaar" for k, _ in d[1])][0]
    print("Redaction example:")
    print("  before:", ex[0]); print("  after: ", redact(ex[0]))
    print("\nNotes: Verhoeff rejects about 90% of random 12-digit order IDs but not all; context words remove most of the rest.")
    print("Recall stays 1.00 here only because every true identifier in this synthetic set has a nearby keyword; real text is")
    print("messier, so measure recall on your own labelled sample. Names, addresses and free-text health details need NER or an")
    print("LLM-based detector; patterns cannot find them. Spoken numbers need transcript handling.")

if __name__ == "__main__":
    run()
