"""Small statistical baselines, a controlled failure and optional local chat inference."""

import json
from collections import Counter
from http.client import HTTPConnection
from math import log

from .core import DATA, LABELS, data_id, digest, norm, read_csv


class WordModel:
    """Class-conditional language model with equal priors and add-one smoothing."""

    def __init__(self, training, interpolation):
        self.interpolation = interpolation
        self.words = {y: Counter() for y in LABELS}
        self.pairs = {y: Counter() for y in LABELS}
        self.contexts = {y: Counter() for y in LABELS}
        for row in training:
            y = row["label"]
            tokens = norm(row["report"]).split()
            self.words[y].update(tokens)
            self.pairs[y].update(zip(tokens, tokens[1:]))
            self.contexts[y].update(tokens[:-1])
        self.size = len(set().union(*self.words.values())) + 1  # one unknown token
        self.totals = {y: sum(self.words[y].values()) for y in LABELS}

    def likelihood(self, y, tokens):
        total = 0.0
        for i, word in enumerate(tokens):
            p = (self.words[y][word] + 1) / (self.totals[y] + self.size)
            if i and self.interpolation:
                prev = tokens[i - 1]
                q = (self.pairs[y][prev, word] + 1) / (self.contexts[y][prev] + self.size)
                p = (1 - self.interpolation) * p + self.interpolation * q
            total += log(p)
        return total

    def predict(self, report):
        tokens = norm(report).split()
        return max(LABELS, key=lambda y: self.likelihood(y, tokens))


def collect(cases, name, predict):
    # The predictor sees only the input text. The evaluator owns the answer key.
    return {"name": name, "dataset": data_id(cases),
            "outputs": {c.id: predict(c.report) for c in cases}}


def offline(cases):
    path = DATA / "training.csv"
    training = read_csv(path, ["label", "report"])
    texts = [norm(row["report"]) for row in training]
    if set(texts) & {norm(c.report) for c in cases} or len(set(texts)) != len(texts):
        raise ValueError("Repeated training text or train/evaluation overlap")
    if {row["label"] for row in training} != set(LABELS):
        raise ValueError("Invalid training labels")
    runs = []
    for name, mix in [("Unigram", 0.0), ("Interpolated bigram", 0.7)]:
        model = WordModel(training, mix)
        run = collect(cases, name, model.predict)
        run.update(training_sha256=digest(path), bigram_weight=mix)
        runs.append(run)
    return runs


def canary(cases):
    """Deliberate faults in an answer key. Never present these as inference results."""
    if not {"PAY-05", "ORD-01", "REF-03", "DAT-03"}.issubset(c.id for c in cases):
        raise ValueError("The injected fault demo requires the main suite")
    expected = {c.id: c.expected for c in cases}
    before = {"ORD-01": "REVIEW", "DAT-03": "REVIEW", "REF-03": "REVIEW"}
    after = {"PAY-05": "ALLOW"}
    return [{"name": f"Injected {name}", "dataset": data_id(cases), "outputs": expected | faults}
            for name, faults in [("baseline", before), ("candidate", after)]]


def chat(cases, name, port):
    """Call an already running, loopback-only OpenAI-compatible chat server."""
    policy = (DATA / "policy.txt").read_text(encoding="utf-8").strip()
    settings = {"model": name, "temperature": 0, "max_tokens": 16}

    def predict(report):
        body = {**settings, "messages": [{"role": "system", "content": policy},
                                        {"role": "user", "content": report}]}
        conn = HTTPConnection("127.0.0.1", port, timeout=90)
        try:
            conn.request("POST", "/v1/chat/completions", json.dumps(body),
                         {"Content-Type": "application/json"})
            response = conn.getresponse()
            if response.status != 200:
                raise ValueError(f"Chat endpoint returned HTTP {response.status}")
            result = json.loads(response.read())
            try:
                answer = result["choices"][0]["message"]["content"]
            except (KeyError, TypeError, IndexError) as exc:
                raise ValueError("Invalid chat response structure") from exc
            if not isinstance(answer, str):
                raise ValueError("Chat response lacks text")
            return answer
        finally:
            conn.close()

    return {**collect(cases, name, predict), "settings": settings}
