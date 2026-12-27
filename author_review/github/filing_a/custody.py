"""Single-run restricted receipt store and approved-session adapter.

No built-in session, secrets, scheduler, approval source or entry point.
Supply a private, access-controlled parent directory on a POSIX filesystem.
"""
from dataclasses import dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
from struct import Struct

if __package__:
    from . import acquisition as a
else:
    import acquisition as a


FILE = "receipts.bin"
FRAME = Struct(">IQ")
DIR = os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY
ZERO = "0" * 64


def require(condition, reason):
    if not condition:
        raise a.Stop(reason)


def roster_digest(roster):
    require(type(roster) is tuple and len(roster) == 30 and all(
        type(pair) is tuple and len(pair) == 2 and type(pair[0]) is int and pair[0] > 0
        and type(pair[1]) is str and re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", pair[1])
        and pair[1].split("/")[1] not in (".", "..") for pair in roster)
        and len(dict(roster)) == len({name.lower() for _, name in roster}) == 30,
        "invalid identity frame")
    return sha256(a.encoded(roster)).hexdigest()


def _planned(meta, names):
    """Rebuild from the fixed grammar. Never dispatch an arbitrary logged URL."""
    repo, kind, pos = meta["repo"], meta["stage"], meta["position"]
    require(type(repo) is int and repo in names and type(pos) is str and
            re.fullmatch("[1-9][0-9]*", pos), "unplanned repository or position")
    if kind in ("listing-1", "listing-2"):
        req = a.pulls(repo, names[repo], int(kind[-1]), int(pos))
    else:
        require(kind in a.FEEDS, "unplanned detail")
        variables = json.loads(meta["request_body"], object_pairs_hook=a.unique)["variables"]
        cursor, comment = variables["after"], variables.get("id")
        require(cursor is None or type(cursor) is str and cursor, "bad cursor")
        if kind == "comment-edits":
            require(type(comment) is str and comment, "missing scoped comment")
        req = a.detail(repo, names[repo], kind, int(pos), cursor, comment)
    require((meta["url"], meta["method"], meta["headers"], meta["request_body"]) ==
            (req.url, req.method, [list(h) for h in req.headers], req.body.decode()),
            "request outside approved grammar")
    return req


@dataclass(frozen=True)
class Checkpoint:
    head: str = ZERO
    records: int = 0
    requests: int = 0
    retained: int = 0
    state: str = "ready"


def _advance(old, metadata, size, digest, names):
    meta = json.loads(metadata.decode("utf8"), object_pairs_hook=a.unique)
    require(a.encoded(meta) == metadata and meta["previous"] == old.head and
            meta["projection"] == digest, "broken receipt chain")
    event = meta["event"]
    require(old.state != "stopped", "event after global stop")
    count, used = old.requests + int(event == "issued"), old.retained + size
    require(type(meta["count"]) is type(meta["retained"]) is int and
            count == meta["count"] <= a.COUNT and used == meta["retained"] <= a.SIZE and
            bool(size) == (event == "projected"), "receipt accounting")
    pending = None
    if event == "global-stop":
        state = "stopped"
    elif event == "source-gap":
        require(old.state in ("ready", "received"), "source gap out of order")
        state = "ready"
    elif event == "issued":
        require(old.state == "ready", "overlapping request")
        pending = _planned(meta, names)
        state = "issued"
    elif event in ("received", "untimed-response", "transport-failure"):
        require(old.state == "issued", "unmatched response")
        state = "received" if event == "received" else "aborted"
    elif event == "projected":
        require(old.state == "received", "unmatched projection")
        state = "ready"
    else:
        require(old.state == "ready" and event in ("screen", "exclude", "disposition"),
                "unknown or misplaced receipt")
        state = "ready"
    return Checkpoint(sha256(metadata).hexdigest(), old.records+1, count, used, state), pending


def _write(fd, data):
    remaining = memoryview(data)
    while remaining:
        n = os.write(fd, remaining)
        require(n > 0, "short write")
        remaining = remaining[n:]


class Journal:
    """Exclusive new run. A failed or closed journal can never be resumed."""

    def __init__(self, directory, roster):
        self.roster_sha256 = roster_digest(roster)
        self._names = dict(roster)
        self.checkpoint, self._ticket = Checkpoint(), None
        self._fd = None
        directory = Path(directory)
        parent = os.open(directory.parent, DIR)
        try:
            os.mkdir(directory.name, mode=0o700, dir_fd=parent)
            os.fsync(parent)
            child = os.open(directory.name, DIR, dir_fd=parent)
            try:
                self._fd = os.open(FILE, os.O_CREAT | os.O_EXCL | os.O_APPEND |
                                   os.O_NOFOLLOW | os.O_WRONLY, 0o600, dir_fd=child)
                _write(self._fd, self.roster_sha256.encode("ascii"))
                os.fsync(self._fd)
                os.fsync(child)
            except BaseException:
                self.close()
                raise
            finally:
                os.close(child)
        finally:
            os.close(parent)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def close(self):
        fd, self._fd, self._ticket = self._fd, None, None
        if fd is not None:
            os.close(fd)

    def __call__(self, record):
        require(self._fd is not None, "journal closed")
        try:
            require(type(record) is a.Receipt and type(record.metadata) is bytes and
                    type(record.projection) is bytes, "receipt type")
            meta, payload = record.metadata, record.projection
            checkpoint, ticket = _advance(self.checkpoint, meta, len(payload),
                                          sha256(payload).hexdigest(), self._names)
            _write(self._fd, FRAME.pack(len(meta), len(payload)))
            _write(self._fd, meta)
            _write(self._fd, payload)
            os.fsync(self._fd)
            self.checkpoint, self._ticket = checkpoint, ticket
            return True
        except BaseException:
            self.close()
            raise

    def claim(self, request):
        """Allow the approved transport one attempt after durable issuance."""
        expected, self._ticket = self._ticket, None
        require(expected is not None and type(request) is a.Request and request == expected,
                "missing or mismatched durable issuance")
        return expected


def replay(directory, roster, *, expected_head):
    """Verify all frames and payload hashes against an independently held head."""
    root = os.open(directory, DIR)
    try:
        fd = os.open(FILE, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=root)
    finally:
        os.close(root)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(fd)
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "invalid receipt file")
        require(stream.read(64) == roster_digest(roster).encode("ascii"), "wrong roster")
        state, names = Checkpoint(), dict(roster)
        while header := stream.read(FRAME.size):
            require(len(header) == FRAME.size, "torn frame")
            length, size = FRAME.unpack(header)
            require(0 < length and length + size <= info.st_size - stream.tell()
                    and size <= a.SIZE, "invalid frame length")
            meta = stream.read(length)
            digest = sha256()
            remaining = size
            while remaining:
                part = stream.read(min(remaining, 1024**2))
                require(part, "truncated projection")
                digest.update(part)
                remaining -= len(part)
            state, _ = _advance(state, meta, size, digest.hexdigest(), names)
        require(state.records and state.head == expected_head and state.state in ("ready", "stopped"),
                "incomplete journal or checkpoint mismatch")
        return state


class HTTPS:
    """One verified request through a controller-supplied, no-retry session.

    The approving controller must enforce a single transport attempt with TLS
    validation and no redirects, extra calls, cache or session state changes.
    This adapter cannot establish those facts about an arbitrary session.
    """

    def __init__(self, session, journal, *, approved, roster_sha256, clock, authorize,
                 timeout, max_bytes):
        a.timeline.frame(approved)
        require(type(journal) is Journal and journal.roster_sha256 == roster_sha256,
                "unapproved roster")
        require(type(timeout) is int and timeout > 0 and type(max_bytes) is int
                and 0 < max_bytes <= a.SIZE, "transport reserves")
        self.session, self.journal, self.clock = session, journal, clock
        self.authorize, self.timeout, self.max_bytes = authorize, timeout, max_bytes
        self.halted = False

    def __call__(self, request):
        require(not self.halted, "transport stopped")
        self.halted = True
        expected = self.journal.claim(request)
        try:
            now = a.timeline.utc(self.clock())
            a.timeline.check_stage("acquire", now)
            require(self.authorize(expected, now) is True, "acquisition gate closed")
            with self.session.request(expected.method, expected.url, headers=dict(expected.headers),
                                      data=expected.body or None, verify=True, allow_redirects=False,
                                      timeout=self.timeout, stream=True) as r:
                require(r.url == expected.url and not r.history, "unexpected response route")
                status = r.status_code
                require(type(status) is int and 100 <= status <= 599, "invalid response status")
                headers = {k.lower(): v for k, v in r.headers.items()}
                body = bytearray()
                for block in r.iter_content(chunk_size=65536):
                    require(type(block) is bytes and len(body) + len(block) <= self.max_bytes,
                            "entity ceiling")
                    body.extend(block)
                if headers.get("content-encoding", "identity") == "identity" and "content-length" in headers:
                    require(int(headers["content-length"]) == len(body), "incomplete entity")
                if status == 200:
                    require(headers.get("content-type", "").split(";")[0].lower() ==
                            "application/json", "unexpected entity type")
                    if expected.method == "GET":
                        require(headers.get("x-github-api-version-selected") == a.VERSION,
                                "REST version not confirmed")
                exhausted = (status in (401, 403, 429, 451) or "retry-after" in headers or
                             int(headers.get("x-ratelimit-remaining", "1")) <= 0)
                self.halted = exhausted
                return a.Response(status, bytes(body), True, headers.get("link", ""), exhausted)
        except Exception:
            self.halted = True
            raise a.Stop("approved exchange unavailable") from None
