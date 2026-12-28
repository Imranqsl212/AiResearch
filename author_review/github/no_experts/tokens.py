"""Offline prompt budgeting. Read only pinned tokenizer metadata and renderer source."""
import argparse
from pathlib import Path
import io
import struct
import hashlib
import heapq
import json
import re
import unicodedata as ud

PIN = {
    "model": "olmo-3:7b-instruct", "version": "0.35.0",
    "manifest": "ea72df8c85d75c6783ab0d00278803c53a634fc9d0fe38d3fd4ab6f35adbdbb2",
    "engine": "0b0650a962dda61ec0598141ea11e3b688d225e926c9c00bc2c299d0ed34c4f8",
    "template": "b507b9c2f6ca642bffcd06665ea7c91f235fd32daeefdf875a0f938db05fb315",
    "tokenizer_info": "ca08833bbb7a3bda99bc1f56b04391d8f4589920bc8cf81f34f98c3b6fbb95bf",
}
# Digest of canonical JSON [prefix,suffix], historical main/olmo renderer.
FRAME = "bbd20710a09dfbe3e2cddd7f43fcb9914f28bcd832d40310909921c9e223a6fc"
TARGET = "dfc7e5c9eb6924cfef09f1b30c8913dd731e42c13c9b132626baa18708dd6815"
REQUEST = "162519f54ecbd5a5873ac1701a921ddd6a9004c60f5573f7edf07f1badbc0724"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def wire(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False).encode("utf8")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def _alphabet():
    extra = iter(range(256, 512))
    return tuple(chr(i if 33 <= i <= 126 or 161 <= i <= 172 or 174 <= i <= 255
                     else next(extra)) for i in range(256))


BYTE = _alphabet()
SPLIT = re.compile(r"'(?i:s|d|m|t|ll|ve|re)|[^\r\na-zA-Z0-9]?[a-zA-Z]+|[0-9]{1,3}"
                   r"| ?[^\sa-zA-Z0-9]+[\r\n]*|\s*[\r\n]+|\s+(?!\S)|\s+")


def _shadow(c):
    if c.isascii():
        return c
    # Preserve character offsets while matching Unicode Letter and Number classes.
    return {"L": "x", "N": "0"}.get(ud.category(c)[0], c)


class _Counter:
    def __init__(self, tokenizer):
        t = {k.removeprefix("tokenizer.ggml."): v for k, v in tokenizer.items()}
        require(t["model"] == "gpt2" and t["pre"] == "llama-bpe"
                and t["add_bos_token"] is False and t.get("add_eos_token", False) is False,
                "unsupported tokenizer flags")
        self.vocab = set(t["tokens"])
        self.special = {s for s, kind in zip(t["tokens"], t["token_type"], strict=True)
                        if kind in (2, 3, 4)}
        require({"<|im_start|>", "<|im_end|>"} <= self.special and "" not in self.special,
                "special tokens")
        self.boundary = re.compile("(" + "|".join(map(re.escape, sorted(
            self.special, key=lambda x: (-len(x), x)))) + ")")
        self.rank = {}
        for rank, pair in enumerate(t["merges"]):
            self.rank.setdefault(pair, rank)

    def piece(self, raw):
        word = "".join(BYTE[b] for b in raw.encode("utf8"))
        if word in self.vocab:
            return 1
        parts = list(word)
        # Leftmost pair of lowest rank. Recheck queued edges after adjacent merges.
        size = len(parts)
        left = list(range(-1, size - 1))
        right = list(range(1, size + 1))
        queue = []

        def offer(i):
            if i >= 0 and right[i] < size:
                j = right[i]
                rank = self.rank.get(parts[i] + " " + parts[j])
                if rank is not None:
                    heapq.heappush(queue, (rank, i, j, parts[i], parts[j]))

        for i in range(size):
            offer(i)
        while queue:
            _, i, j, a, b = heapq.heappop(queue)
            if right[i] != j or parts[i] != a or parts[j] != b:
                continue
            parts[i], parts[j] = a + b, ""
            right[i] = right[j]
            if right[i] < size:
                left[right[i]] = i
            offer(left[i])
            offer(i)
        require(all(not x or x in self.vocab for x in parts), "unsupported BPE fallback")
        return sum(bool(x) for x in parts)

    def count(self, framed):
        total = 0
        for i, section in enumerate(self.boundary.split(framed)):
            if i % 2:
                total += 1
                continue
            shadow = "".join(map(_shadow, section))
            position = 0
            for match in SPLIT.finditer(shadow):
                require(match.start() == position, "tokenization gap")
                total += self.piece(section[position:match.end()])
                position = match.end()
            require(position == len(section), "tokenization incomplete")
        return total


HEADER_SIZE = 3939969
HEADER = '9ece7805eddd08707aebe2e5b5e3d5eb14340ee24b5c303dbe7b935bddd3f6bb'
RENDERER = '86d7d2cc021fb5768acefaff8b5be0f715d78b350e2ce1194a4587b39a2c53a0'
SCALAR = {0:"B",1:"b",2:"H",3:"h",4:"I",5:"i",6:"f",7:"?",10:"Q",11:"q",12:"d"}


def tokenizer(raw):
    require(len(raw) == HEADER_SIZE and sha(raw)==HEADER, 'pinned metadata bytes required')
    stream = io.BytesIO(raw)

    def num(code):
        return struct.unpack('<'+code, stream.read(struct.calcsize('<'+code)))[0]

    def string():
        return stream.read(num("Q")).decode('utf8')

    def item(kind):
        return string() if kind == 8 else num(SCALAR[kind])

    require(struct.unpack('<4sIQQ',stream.read(24)) == (b'GGUF',3,355,33), 'header format')
    tok = {}
    for _ in range(33):
        key, kind = string(), num('I')
        if kind == 9:
            elem, length = num('I'), num('Q')
            value = [item(elem) for _ in range(length)]
        else:
            value = item(kind)
        if key.startswith('tokenizer.') and key != 'tokenizer.chat_template':
            tok[key] = value
    require(stream.tell()==len(raw), 'incomplete parse')
    scores = tok['tokenizer.ggml.scores']
    require(all(type(x) is float and x.is_integer() and abs(x)<2**24 for x in scores), 'score')
    tok['tokenizer.ggml.scores'] = list(map(int,scores))
    require(sha(wire(tok)) == PIN['tokenizer_info'], 'tokenizer projection')
    return tok


def framing(raw):
    require(sha(raw)==RENDERER, 'pinned renderer source required')

    def phrase(name):
        entry, = re.findall(r'^\s*'+name+r'\s*=\s*("[^"\n]*")\s*$', raw.decode(), re.M)
        return json.loads(entry)

    system = phrase('olmo3DefaultSystemMessage')+phrase('olmo3NoFunctionsMessage')+'<functions></functions>'
    return ('<|im_start|>system\n'+system+'<|im_end|>\n<|im_start|>user\n',
            '<|im_end|>\n<|im_start|>assistant\n')


def budget(messages, spec, header, source, template):
    require(sha(wire(spec['profile_target'])) == TARGET and sha(wire(spec['request'])) == REQUEST
            and sha(template) == PIN['template'], "profile or settings changed")
    prefix, suffix = framing(source)
    require(sha(wire([prefix, suffix])) == FRAME, "renderer projection")
    counter = _Counter(tokenizer(header))
    return check_lengths(messages, counter, prefix, suffix)


def check_lengths(messages, counter, prefix, suffix):
    require(set(messages) == {(arm, bits) for arm in ("shown", "withheld")
                              for bits in ("00","01","10","11")}, "missing layout")
    records = {}
    for key, msg in messages.items():
        require(not counter.boundary.search(msg), "special marker in user data")
        wrapped = prefix + msg + suffix
        count = counter.count(wrapped)
        require(type(count) is int and 0 < count, "token counter")
        records[key] = dict(content_sha256=sha(msg.encode()), framed_sha256=sha(wrapped.encode()),
                            tokens=count, fits=count <= 8192-24)
    return records


def check_file(path, expected, size=None):
    require(path.is_file() and not path.is_symlink(), 'expected ordinary local file '+path.name)
    require(size is None or path.stat().st_size == size,'artifact size '+path.name)
    with path.open('rb') as f:
        require(hashlib.file_digest(f,'sha256').hexdigest()==expected,'artifact digest '+path.name)
    return expected


def installation(directory):
    """Read the future host's staged files without installing or starting them."""
    spec = json.loads(Path(__file__).with_name("manifest.json").read_bytes())
    require(sha(wire(spec["profile_target"])) == TARGET, "profile")
    target = spec['profile_target']
    profile = target['profile']
    checks = {}
    for name,h in [('manifest.json',profile['manifest']),('ollama',profile['engine']),
                   ('ollama-linux-amd64.tar.zst',target['linux_amd64_archive_sha256']),
                   ('show-template.txt',profile['template']),('olmo3.go',RENDERER)]:
        checks[name] = check_file(directory/name,h)
    for part in target['model_parts']:
        name = part['digest'].replace(':','-')
        checks[name] = check_file(directory/name, part['digest'][7:],part['size'])
        if part['mediaType']=='application/vnd.ollama.image.model':
            with (directory/name).open('rb') as f:
                header = f.read(HEADER_SIZE)
    tokenizer(header)
    require(sha(wire(framing((directory/"olmo3.go").read_bytes()))) == FRAME, "renderer")
    return dict(scope="static artifacts only, no machine or rights attestation", files=checks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    print(json.dumps(installation(parser.parse_args().directory), sort_keys=True, indent=2))
