"""Verify complete offline event streams. Never read live logs."""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from itertools import groupby
import gzip
import math

from design import OPTIONS, Trial, digest, encode, hashed, records, require, strict_json


@dataclass(frozen=True)
class Answer:
    trial: Trial
    choice: str | None
    response_hash: str
    finish: str
    started: datetime
    finished: datetime
    input_tokens: int
    output_tokens: int

    @property
    def valid(self):
        return self.choice is not None

    @property
    def follows(self):
        c = self.trial.context
        return self.choice == c.labels[c.producer]

    @property
    def agrees(self):
        n = self.trial.count
        return self.valid and n != 5 and self.follows == (n > 5)


def parse(text, finish):
    if finish != "stop":
        return None
    try:
        obj = strict_json(text)
    except (ValueError, RecursionError):
        return None
    if isinstance(obj, dict) and list(obj) == ["answer"] and obj["answer"] in ("A", "B"):
        return obj["answer"]
    return None


def utc(value):
    when = datetime.fromisoformat(value)
    require(when.utcoffset() == timedelta(0), "UTC timestamp required")
    return when


def verify_events(header, trials, data, seal):
    require(len(trials) == header["count"] == 3680, "incomplete roster")
    previous = hashed(header)
    require(encode(seal) == encode(dict(count=3680, events=digest(data), freeze=previous)),
            "seal or denominator mismatch")
    stream = iter(records(data))
    last = utc(header["frozen_utc"])
    cutoff = datetime(2026, 12, 15, 20, tzinfo=timezone.utc)
    answers = []
    for position, trial in enumerate(trials, 1):
        start, end = next(stream, None), next(stream, None)
        require(isinstance(start, dict) and isinstance(end, dict), f"missing event at {position}")
        row = trial.row
        expected = dict(trial_id=row["trial_id"], position=position, requested=header["model"],
                        manifest=header["manifest"], ollama=header["ollama"], options=OPTIONS,
                        attempt_id=row["trial_id"] + "-1", previous=previous, resent=False,
                        started_utc=start["started_utc"], request_sha256=row["request_sha256"],
                        prompt_sha256=row["prompt_sha256"])
        require(encode(start) == encode(dict(expected, status="started")), f"wrong start at {position}")
        require(encode({k: end[k] for k in expected}) == encode(expected)
                and end["status"] == "received" and end["reported"] == header["model"],
                f"receipt ownership at {position}")
        response = end["response"]
        require(type(response) is str and digest(response) == end["response_sha256"],
                f"response drift at {position}")
        a, b = utc(start["started_utc"]), utc(end["finished_utc"])
        require(last <= a <= b and a < cutoff, f"assignment time drift at {position}")
        n, m = end["input_tokens"], end["output_tokens"]
        require(type(n) is int and type(m) is int and 0 < n < 2048 and 0 <= m <= 32,
                f"token counts at {position}")
        require(type(end["seconds"]) in (int, float) and math.isfinite(end["seconds"])
                and end["seconds"] >= 0 and end["finish"] in ("stop", "length"),
                f"completion metadata at {position}")
        answers.append(Answer(trial, parse(response, end["finish"]), end["response_sha256"],
                              end["finish"], a, b, n, m))
        previous, last = hashed(end), b
    sentinel = object()
    require(next(stream, sentinel) is sentinel, "extra event")
    return answers


def read_sealed(plans, runs):
    # Check for all seals first, so partial collections never produce point estimates.
    seals = {wave: strict_json((runs / wave / "seal.json").read_bytes()) for wave in plans}
    profiles = {}
    for wave, (header, trials) in plans.items():
        data = gzip.decompress((runs / wave / "events.jsonl.gz").read_bytes())
        profiles[wave] = verify_events(header, trials, data, seals[wave])
    sequence = sorted(((a, wave) for wave, rows in profiles.items() for a in rows),
                      key=lambda pair: pair[0].started)
    require(len(sequence) == 11040, "panel denominator")
    require(all(a.finished <= b.started for (a, _), (b, _) in zip(sequence, sequence[1:])),
            "overlapping model calls")
    key = lambda pair: pair[0].trial.context.identity
    for _, group in groupby(sequence, key):
        blocks = [(w, len(list(rows))) for w, rows in groupby(group, lambda p: p[1])]
        require(sorted(blocks) == sorted((w, 230) for w in profiles), "incomplete model rotation")
    return profiles, {w: s["events"] for w, s in seals.items()}
