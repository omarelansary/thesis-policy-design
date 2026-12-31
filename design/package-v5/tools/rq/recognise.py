"""WS36 (AUTH-135): find the most similar earlier request by its words. No task number is read.
The memory is a list of earlier requests: {"request": text, "tools": [names] or null}. null = that session did not end by its own completion; it stays in the memory, so that a repeat of it is matched to it (and then predicted) instead of to a wrong neighbour.
Similarity: cosine of word counts weighted by rarity in the memory, the same as Sim in ws8_memory.py (22 December). Bound 0.5, fixed on 22 December."""
import collections, json, math, re
BOUND = 0.5
STOP = set("a an the of in on to for from with and or my me i is are be as at by it its this that all any have has do not no you your please into if".split())
words = lambda s: [w for w in re.findall(r"[a-z]+", s.lower()) if w not in STOP]


class Memory:
    def __init__(self, items):
        self.items = items; df = collections.Counter(w for x in items for w in set(words(x["request"])))
        self.idf = lambda w: math.log(1 + (len(items) + 1) / (df.get(w, 0) + 1)); self.v = [self.vec(x["request"]) for x in items]

    def vec(self, s):
        v = {w: n * self.idf(w) for w, n in collections.Counter(words(s)).items()}; z = math.sqrt(sum(x * x for x in v.values())) or 1
        return {w: x / z for w, x in v.items()}

    def best(self, request):
        q = self.vec(request)
        return max(((sum(x * v.get(w, 0) for w, x in q.items()), -i) for i, v in enumerate(self.v)), default=(0, 0))


def load(path): return Memory(json.load(open(path))["requests"])


def find(memory, request):
    """{} = nothing to reuse, the policy predicts."""
    s, i = memory.best(request)
    if s < BOUND or not memory.items[-i]["tools"]: return {}
    return {"tools": list(memory.items[-i]["tools"]), "source": f"earlier request {-i}, similarity {s:.3f}"}
