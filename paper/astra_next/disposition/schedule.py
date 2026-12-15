"""Receipt-only checks for closed, unavailable and interrupted schedules."""
from dataclasses import dataclass
from datetime import datetime

from ..record import started
from ..usage.reader import Wave, digest, encode, parse, receipt, require, utc


@dataclass
class Journal:
    wave: Wave
    prefix: bytes = b""
    unresolved: tuple | None = None
    terminal_error: bool = False

    @property
    def received(self):
        return self.wave.receipts or ()

    @property
    def sealed(self):
        return self.wave.events_sha256 is not None

    def intervals(self):
        return [(r.start, r.end) for r in self.received] + ([self.unresolved] if self.unresolved else [])

    def counts(self):
        n = len(self.received)
        return dict(assigned=len(self.wave.rows),
                    max_output_tokens=self.wave.header["maximum_output_tokens"],
                    received=n, unresolved=int(self.unresolved is not None),
                    no_record=len(self.wave.rows)-n-int(self.unresolved is not None),
                    missing=len(self.wave.rows)-n,
                    input_tokens=sum(r.input_tokens for r in self.received),
                    output_tokens=sum(r.output_tokens for r in self.received),
                    client_us=sum(r.elapsed_us for r in self.received))

    def describe(self):
        span = self.intervals()
        status = "sealed" if self.sealed else "prefix" if self.prefix else "absent"
        return dict(status=status, **self.counts(),
                    frozen_utc=self.wave.header["frozen_utc"],
                    unresolved_event=("uncertain" if self.terminal_error else
                                      "started" if self.unresolved else None),
                    freeze_sha256=digest(encode(self.wave.header)),
                    events_sha256=digest(self.prefix) if self.prefix else self.wave.events_sha256,
                    first_start=span[0][0].isoformat(timespec="microseconds") if span else None,
                    last_record=span[-1][1].isoformat(timespec="microseconds") if span else None)


def interrupted(wave, raw):
    """Partial delivery may end with *one* unresolved start, never a skipped assignment."""
    require(wave.events_sha256 is None and wave.receipts is None, "unexpected sealed data")
    h = wave.header
    events = [parse(r) for r in raw.split(b"\n")[:-1]]
    require(events and b"".join(encode(r)+b"\n" for r in events) == raw, "incomplete or noncanonical journal")
    require(len(events) <= 2*len(wave.rows), "prefix too long")
    previous = digest(encode(h))
    prior = utc(h["frozen_utc"])
    receipts, unresolved, terminal = [], None, False
    for i in range(0, len(events), 2):
        row, first = wave.rows[i//2], events[i]
        second = events[i+1] if i+1 < len(events) else None
        if second is not None and second.get("status") == "received":
            r = receipt(first, second, h, row, previous, prior)
            receipts.append(r)
            previous, prior = digest(encode(second)), r.end
            continue
        # The collector writes started before dispatch and may lose the connection.
        # A bare start is also ambiguous. Charge no completion or output tokens.
        require(i+2 >= len(events), "records after unresolved start")
        planned = dict(position=row.position, trial_id=row.trial, prompt_sha256=row.prompt,
                       request_sha256=row.request,
                       options=dict(num_ctx=row.setting[1], num_predict=row.setting[2],
                                    seed=h["seed"], temperature=0))
        begin = utc(first.get("started_utc"))
        require(begin >= prior and encode(first) == encode(started(h, planned, previous, first["started_utc"])),
                "unmatched start metadata")
        end = begin
        if second is not None:
            reason = second.get("reason")
            require(isinstance(reason, str) and reason.isidentifier(), "uncertain reason")
            end = utc(second.get("finished_utc"))
            require(end >= begin and encode(second) == encode(dict(first, status="uncertain", reason=reason,
                    finished_utc=second["finished_utc"])), "invalid uncertain receipt")
            terminal = True
        unresolved = (begin, end)
    require(len(receipts) < len(wave.rows), "complete journal without a seal")
    wave.receipts = receipts
    return Journal(wave, raw, unresolved, terminal)


def totals(journals):
    counts = [j.counts() for j in journals]
    return {k:sum(r[k] for r in counts) for k in counts[0]}


def disposition(study, blocks, journals, first_before, stop, predecessor, as_of):
    """Check a *single* contiguous prefix of the registered two-profile order."""
    first_before = datetime.fromisoformat(first_before)
    stop = datetime.fromisoformat(stop)
    intervals = {k:j.intervals() for k,j in journals.items()}
    prior = predecessor
    seen = dict.fromkeys(journals, 0)
    first, gap, unresolved = True, False, False
    for name, lo, hi in blocks:
        j = journals[name]
        require(seen[name] == lo < hi <= len(j.wave.rows), "schedule gap "+name)
        seen[name] = hi
        for i in range(lo, hi):
            if i >= len(intervals[name]):
                gap = True
                continue
            require(not gap and not unresolved, "non-prefix "+study)
            start, end = intervals[name][i]
            require(prior is not None and prior <= start <= end <= as_of, "predecessor or chronology "+study)
            require(start < stop and (not first or start < first_before), "deadline "+study)
            first, prior = False, end
            unresolved = i >= len(j.received)
    require(all(seen[k] == len(j.wave.rows) for k,j in journals.items()), "roster coverage "+study)
    if first:
        require(predecessor is None or first_before <= as_of, "launch window open "+study)
        status = "absent"
        reason = ("incomplete predecessor" if predecessor is None else
                  "predecessor too late" if predecessor >= first_before else "no start in window")
    elif gap or unresolved:
        # A bare start may still have a reply in flight. An explicit collector
        # uncertainty, by contrast, is terminal under the no-repeat rule.
        require(stop <= as_of or (unresolved and any(j.terminal_error for j in journals.values())),
                "delivery window open "+study)
        status = "partial"
        reason = "unresolved send" if unresolved else "prefix at cutoff"
    else:
        require(all(j.sealed for j in journals.values()), "unsealed full schedule "+study)
        status, reason = "complete", "both seals verified"
    return dict(status=status, reason=reason, totals=totals(journals.values()),
                profiles={k:j.describe() for k,j in sorted(journals.items())})
