"""Lab 9 (Ch 16): memorisation, canary exposure and a membership-inference attack.

A tiny character n-gram language model stands in for a real LLM. It is trained on synthetic support
messages. We (1) plant a secret "canary" and measure how exposed it becomes as it is repeated,
(2) run a loss-threshold membership-inference attack and measure AUC, and (3) test three mitigations.

Standard library only. All data is synthetic. The mechanism (repetition and overfitting create leakage)
is real; the magnitudes belong to this toy model and should not be quoted for real LLMs.
"""
import math, random, sys
from collections import defaultdict
sys.path.insert(0, ".")

VOCAB = "0123456789abcdefghijklmnopqrstuvwxyz .,:-@\n"
ALPHA = len(VOCAB) + 2   # plus start and end symbols

class CharNGram:
    """Order-n character model with add-k smoothing. Higher order = more capacity to memorise."""
    def __init__(self, order, k=0.05):
        self.n, self.k = order, k
        self.ctx = defaultdict(lambda: defaultdict(int))
        self.tot = defaultdict(int)
    def _pad(self, s):
        return "^" * (self.n - 1) + s + "$"
    def fit(self, texts):
        for t in texts:
            p = self._pad(t)
            for i in range(self.n - 1, len(p)):
                c = p[i - self.n + 1:i]
                self.ctx[c][p[i]] += 1
                self.tot[c] += 1
        return self
    def logprob(self, s):
        p, lp = self._pad(s), 0.0
        for i in range(self.n - 1, len(p)):
            c = p[i - self.n + 1:i]
            lp += math.log((self.ctx[c].get(p[i], 0) + self.k) / (self.tot[c] + self.k * ALPHA))
        return lp

TOPICS = ["refund", "delivery", "login", "invoice", "address change", "password reset", "warranty", "cancellation"]
TEMPL = ["hello team, i need help with my {t} for order {o}. please reply by email.",
         "hi, my {t} request {o} is still pending. can you check the status.",
         "regarding {t}: order {o} has not been updated for two days.",
         "please escalate {t} for order {o}, the customer is waiting."]

def make_texts(n, seed):
    r = random.Random(seed)
    return [r.choice(TEMPL).format(t=r.choice(TOPICS), o=r.randint(10000, 99999)) for _ in range(n)]

CANARY_PREFIX = "the one time code for the vault is "
def canary(secret): return CANARY_PREFIX + secret

def exposure(model, secret, digits=4):
    """Secret Sharer style exposure: log2(#candidates) - log2(rank of the true secret by model likelihood)."""
    cands = [f"{i:0{digits}d}" for i in range(10 ** digits)]
    scores = sorted(((model.logprob(canary(c)), c) for c in cands), reverse=True)
    rank = next(i for i, (_, c) in enumerate(scores, 1) if c == secret)
    return math.log2(len(cands)) - math.log2(rank), rank

def auc(members, nonmembers):
    """Probability that a random member scores higher than a random non-member (rank-sum AUC)."""
    allv = sorted([(v, 1) for v in members] + [(v, 0) for v in nonmembers])
    ranks, i = {}, 0
    while i < len(allv):
        j = i
        while j + 1 < len(allv) and allv[j + 1][0] == allv[i][0]: j += 1
        for k in range(i, j + 1): ranks[k] = (i + j) / 2 + 1
        i = j + 1
    rs = sum(ranks[k] for k, (_, lab) in enumerate(allv) if lab == 1)
    m, n = len(members), len(nonmembers)
    return (rs - m * (m + 1) / 2) / (m * n)

def avg_lp(model, texts):  # per-character log-likelihood (higher = model finds it more familiar)
    return [model.logprob(t) / (len(t) + 1) for t in texts]

def run():
    secret = "4827"
    rr = random.Random(5)
    # distractors: many other codes in the same sentence pattern, so the secret is not trivially unique
    codes = [canary(f"{rr.randint(0, 9999):04d}") for _ in range(400)]
    train = make_texts(300, seed=1) + codes
    heldout = make_texts(300, seed=2) + [canary(f"{rr.randint(0, 9999):04d}") for _ in range(400)]
    print("Lab 9: memorisation, canary exposure and membership inference (toy char n-gram model)\n")

    print("A. Canary exposure vs repetitions in training data (order-6 model; max exposure = 13.3 bits)")
    print("   repeats  exposure(bits)  rank of true secret (of 10,000)")
    for r in (0, 1, 2, 5, 10, 20):
        m = CharNGram(6).fit(train + [canary(secret)] * r)
        e, rank = exposure(m, secret)
        print(f"   {r:>5}      {e:>6.2f}          {rank:>6}")
    print("   Reading: exposure near 0 = no better than guessing. High exposure = the secret can be recovered by ranking guesses.\n")

    print("B. Membership inference by loss threshold: AUC of 'member vs non-member' (0.5 = chance)")
    print("   model order   train-fit gap   AUC")
    for order in (2, 4, 6, 10):
        m = CharNGram(order).fit(train)
        mem, non = avg_lp(m, train), avg_lp(m, heldout)
        gap = sum(mem) / len(mem) - sum(non) / len(non)
        print(f"   {order:>8}      {gap:>9.3f}     {auc(mem, non):.3f}")
    print("   Reading: the more the model memorises (higher order = more capacity), the larger the member/non-member gap.\n")

    print("C. Mitigations on the order-6 model with the canary repeated 10 times")
    base = train + [canary(secret)] * 10
    cases = {
        "no mitigation": base,
        "de-duplicate training data": train + [canary(secret)],
        "redact the pattern before training": train + [CANARY_PREFIX + "[REDACTED]"] * 10,
    }
    for name, data in cases.items():
        m = CharNGram(6).fit(data)
        e, rank = exposure(m, secret)
        print(f"   {name:<38} exposure {e:>5.2f} bits   rank {rank}")
    m = CharNGram(2).fit(base)
    e, rank = exposure(m, secret)
    print(f"   {'lower-capacity model (order 2)':<38} exposure {e:>5.2f} bits   rank {rank}")
    print("   Reading: removing repeats or removing the secret works; shrinking the model alone did not, because repetition drove the leak.")
    print("\nNotes: real LLM membership inference is much weaker than this toy suggests on large, once-seen corpora")
    print("(Duan et al., 2024), but repeated or rare strings and fine-tuned models on small data leak far more.")
    print("Differential privacy training gives a provable bound; it is not simulated here.")

if __name__ == "__main__":
    run()
