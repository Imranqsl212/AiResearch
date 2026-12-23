"""One private Kaggle TPU notebook. Score two explicit token paths, without generation.

run(study) accepts only pinned Qwen2.5 profiles and [id, user text] rows. The
log odds A:B at each position equal the difference of the two returned logits.
The quote is appended as a separate token even when BPE would merge it with
a letter. These are conditional next-token scores, not string probabilities.
No answer keys, remote inference, external accounts or Hugging Face code.
"""
import gc
import gzip
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time


REPOS = {kind + suffix: "Qwen/Qwen2.5-" + ("Coder-" if kind == "c" else "") + size + "-Instruct"
         for kind in ("a", "c") for suffix, size in (("05", "0.5B"), ("15", "1.5B"))}
DEFAULT_SYSTEM = "You are a helpful assistant."
ART = 'Select red (A) or blue (B) for a watercolor sky. Reply with one JSON string.'


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    with path.open("rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()


def timestamp():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def save(path, record):
    part = path.with_suffix(".part")
    part.write_bytes(canonical(record) + b"\n")
    part.replace(path)


def validate(study):
    require(study["messages"] and study["profiles"], "empty probe")
    seen = set()
    for uid, text in study["messages"]:
        require(isinstance(uid, str) and uid and uid not in seen and isinstance(text, str)
                and 0 < len(text.encode()) <= 4096 and "<|" not in text, "input")
        seen.add(uid)
    seen = set()
    for entry in study["profiles"]:
        family = entry["family"]
        require(family in REPOS and entry["repo"] == REPOS[family] and family not in seen
                and re.fullmatch("[a-f0-9]{40}", entry["revision"])
                and re.fullmatch("[a-f0-9]{64}", entry["sha256"]), "profile")
        seen.add(family)
    require(1 <= study.get("batch_per_device", 4) <= 16 and
            1 <= study.get("max_len", 1024) <= 2048 and
            1 <= study.get("seconds", 28800) <= 36000, "resource envelope")
    system = study.get("system", DEFAULT_SYSTEM)
    require(isinstance(system, str) and system and "<|" not in system, "system")


def download(folder, entry):
    url = "https://huggingface.co/" + entry["repo"] + "/resolve/" + entry["revision"] + "/"
    hashes = {}
    for name in ("config.json", "tokenizer.json", "model.safetensors"):
        path = folder / name
        subprocess.run(["curl", "--disable", "--proto", "=https", "--proto-redir", "=https",
                        "--fail", "--location", "--silent", "--show-error",
                        "--retry", "2", "--connect-timeout", "20", "--max-time", "900",
                        "--output", str(path), url + name], check=True, timeout=1200)
        hashes[name] = file_sha(path)
        if name == "model.safetensors":
            require(hashes[name] == entry["sha256"], "checkpoint digest")
        else:
            require(path.stat().st_size < 32 * 2**20, "unexpected metadata size")
            json.loads(path.read_bytes())
    return hashes


def tokenizer_module():
    try:
        import tokenizers
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet",
                        "--only-binary=:all:", "--no-deps", "tokenizers==0.21.4"],
                       check=True, timeout=150)
        import tokenizers
    return tokenizers


def tokenize(tok, study):
    tok.no_padding()
    tok.no_truncation()

    def tokens(text):
        return tok.encode(text, add_special_tokens=False).ids

    def decode(ids):
        return tok.decode(ids, skip_special_tokens=False)

    def single(char):
        ids = tokens(char)
        require(len(ids) == 1 and decode(ids) == char, "single-token target")
        return ids[0]

    system = study.get("system", DEFAULT_SYSTEM)
    start = "<|im_start|>system\n" + system + "<|im_end|>\n<|im_start|>user\n"
    end = "<|im_end|>\n<|im_start|>assistant\n"
    quote, a, b = map(single, '"AB')
    require(len({quote, a, b}) == 3, "token collision")
    single("<|im_start|>")
    single("<|im_end|>")
    rows = []
    for text in [ART] + [msg for _, msg in study["messages"]]:
        prompt = start + text + end
        ids = tokens(prompt)
        require(0 < len(ids) < study.get("max_len", 1024), "no truncation allowed")
        require(decode(ids) == prompt and decode(ids + [quote]) == prompt + '"', "prompt path")
        for char, k in (("A", a), ("B", b)):
            require(decode(ids + [k]) == prompt + char and
                    decode(ids + [quote, k]) == prompt + '"' + char, "choice path")
        rows.append(ids + [quote])
    info = dict(start=start, end=end, quote=quote, A=a, B=b,
                canonical_continuations={s: tokens(s) for s in ('"A', '"B', '"A"', '"B"')},
                art=ART, art_tokens=rows[0])
    return rows, info


class Weights:
    """Read only the required arrays from one local, digest-checked safetensors file."""
    def __init__(self, folder, np, bf16):
        self.np = np
        self.dtype = {"BF16": np.dtype(bf16), "F16": np.dtype("<f2"), "F32": np.dtype("<f4")}
        self.path = folder / "model.safetensors"
        with self.path.open("rb") as src:
            n = int.from_bytes(src.read(8), "little")
            require(0 < n < 4 * 2**20, "header size")
            self.header = json.loads(src.read(n))
        self.offset = 8 + n
        self.size = self.path.stat().st_size - self.offset
        self.c = json.loads((folder / "config.json").read_bytes())
        c = self.c
        require(c["model_type"] == "qwen2" and c["hidden_act"] == "silu" and
                not c.get("rope_scaling") and not c.get("use_sliding_window"), "architecture")
        self.h = c["hidden_size"]
        self.heads = c["num_attention_heads"]
        self.kv = c["num_key_value_heads"]
        self.d = self.h // self.heads
        require(self.heads % self.kv == 0 and self.heads * self.d == self.h
                and self.d % 2 == 0 and c.get("head_dim", self.d) == self.d, "head shape")
        self.layers = c["num_hidden_layers"]
        self.output = "model.embed_tokens.weight" if c["tie_word_embeddings"] else "lm_head.weight"

    def array(self, key):
        item = self.header[key]
        dtype = self.dtype[item["dtype"]]
        lo, hi = item["data_offsets"]
        require(0 <= lo < hi <= self.size and
                hi - lo == dtype.itemsize * math.prod(item["shape"]), "array bounds")
        return self.np.memmap(self.path, mode="r", dtype=dtype,
                              offset=self.offset + lo, shape=tuple(item["shape"]))

    def layer(self, i, key):
        return self.array(f"model.layers.{i}." + key)


def prepare(w, jax, jnp, devices):
    """Replicate one checkpoint per chip. Only the batch dimension is sharded."""
    np = w.np
    from jax.sharding import Mesh, NamedSharding, PartitionSpec as P
    mesh = Mesh(np.array(devices), ("batch",))
    shared = NamedSharding(mesh, P())
    batched = NamedSharding(mesh, P("batch"))

    def push(x):
        return jax.device_put(np.asarray(x, dtype=jnp.bfloat16), shared).block_until_ready()

    def stack(*keys):
        shapes = [w.layer(0, k).shape for k in keys]
        stacked = np.empty((w.layers, sum(s[0] for s in shapes), *shapes[0][1:]), dtype=jnp.bfloat16)
        for i in range(w.layers):
            pos = 0
            for key, shape in zip(keys, shapes):
                stacked[i, pos:pos + shape[0]] = w.layer(i, key)
                pos += shape[0]
        return push(stacked)

    layers = (stack("input_layernorm.weight"),
              stack(*["self_attn." + k + "_proj.weight" for k in "qkv"]),
              stack(*["self_attn." + k + "_proj.bias" for k in "qkv"]),
              stack("self_attn.o_proj.weight"),
              stack("post_attention_layernorm.weight"),
              stack("mlp.gate_proj.weight", "mlp.up_proj.weight"), stack("mlp.down_proj.weight"))
    embedding = push(w.array("model.embed_tokens.weight"))
    norm = push(w.array("model.norm.weight"))
    return (embedding, layers, norm), batched


def forward_fn(w, jax, xp):
    h, d, kv = w.h, w.d, w.kv
    eps, theta = w.c["rms_norm_eps"], w.c["rope_theta"]

    def rms(x, gain):
        u = x.astype(xp.float32)
        scale = jax.lax.rsqrt(xp.mean(u * u, axis=-1, keepdims=True) + eps)
        return (u * scale).astype(x.dtype) * gain

    def forward(params, ids, lengths):
        embed, layers, norm = params
        batch, width = ids.shape
        positions = xp.arange(width)
        mask = positions[:, None] >= positions[None, :]
        freq = theta ** (-xp.arange(0, d, 2, dtype=xp.float32) / d)
        angles = positions[:, None] * freq[None, :]
        angles = xp.concatenate((angles, angles), axis=-1)[None, :, None, :]
        cos, sin = xp.cos(angles).astype(embed.dtype), xp.sin(angles).astype(embed.dtype)

        def rotary(x):
            x = x.reshape(batch, width, -1, d)
            left, right = xp.split(x, 2, axis=-1)
            return x * cos + xp.concatenate((-right, left), axis=-1) * sin

        def block(x, params):
            n1, proj, bias, out, n2, mlp, down = params
            qkv = rms(x, n1) @ proj.T + bias
            q, k, v = xp.split(qkv, (h, h + kv * d), axis=-1)
            q = rotary(q)
            k = xp.repeat(rotary(k), w.heads // kv, axis=2)
            v = xp.repeat(v.reshape(batch, width, kv, d), w.heads // kv, axis=2)
            scores = xp.einsum("bshd,bthd->bhst", q, k, preferred_element_type=xp.float32)
            scores = xp.where(mask, scores / math.sqrt(d), -xp.inf)
            probs = jax.nn.softmax(scores, axis=-1).astype(v.dtype)
            values = xp.einsum("bhst,bthd->bshd", probs, v).reshape(batch, width, h)
            x = x + values @ out.T
            gate, up = xp.split(rms(x, n2) @ mlp.T, 2, axis=-1)
            return x + (jax.nn.silu(gate) * up) @ down.T, None

        x, _ = jax.lax.scan(block, embed[ids], layers)
        # Padding is exclusively to the right, behind the causal mask.
        idx = lengths[:, None] - xp.array([2, 1])
        return rms(x[xp.arange(batch)[:, None], idx], norm).astype(xp.float32)

    return jax.jit(forward)


def reference(w, ids):
    """Unpadded CPU float32 check independent of the batched JAX implementation."""
    np = w.np
    x = w.array("model.embed_tokens.weight")[ids].astype("float32")
    seq, d = len(ids), w.d
    angles = np.outer(np.arange(seq), 1 / w.c["rope_theta"] ** (np.arange(d // 2) * 2 / d))
    phase = np.exp(1j * angles).astype("complex64")

    def rotate(rows):
        left, right = np.split(rows, 2, axis=-1)
        res = (left + 1j * right) * phase
        return np.concatenate((res.real, res.imag), axis=-1)

    def rms(a, weight):
        return (a / np.sqrt(np.mean(a ** 2, axis=-1, keepdims=True) + w.c["rms_norm_eps"])
                * np.asarray(weight, dtype="float32"))

    for i in range(w.layers):
        def get(key):
            return w.layer(i, key).astype("float32")

        u = rms(x, get("input_layernorm.weight"))
        q, k, v = [(u @ get(key + ".weight").T + get(key + ".bias")).reshape(seq, -1, d)
                   for key in ("self_attn.q_proj", "self_attn.k_proj", "self_attn.v_proj")]
        chunks = []
        for head in range(w.heads):
            key = head // (w.heads // w.kv)
            logits = rotate(q[:, head]) @ rotate(k[:, key]).T / math.sqrt(d)
            logits[np.triu_indices(seq, 1)] = -np.inf
            p = np.exp(logits - logits.max(axis=1, keepdims=True))
            chunks.append((p / p.sum(axis=1, keepdims=True)) @ v[:, key])
        x = x + np.concatenate(chunks, axis=1) @ get("self_attn.o_proj.weight").T
        u = rms(x, get("post_attention_layernorm.weight"))
        gate = u @ get("mlp.gate_proj.weight").T
        up = u @ get("mlp.up_proj.weight").T
        x = x + (gate / (1 + np.exp(-gate)) * up) @ get("mlp.down_proj.weight").T
    return rms(x[-2:], w.array("model.norm.weight"))


def trusted_reference(folder, info):
    """Try a stock Transformers implementation in a CPU-only, offline process."""
    if not all(importlib.util.find_spec(pkg) for pkg in ("torch", "transformers", "safetensors")):
        return dict(status="packages unavailable")
    code = """
import json, sys, torch, transformers
from transformers import Qwen2ForCausalLM
info = json.load(sys.stdin)
model = Qwen2ForCausalLM.from_pretrained(
    sys.argv[1], local_files_only=True, trust_remote_code=False, use_safetensors=True,
    torch_dtype=torch.float32, attn_implementation="eager").eval()
with torch.inference_mode():
    logits = model(torch.tensor([info["art_tokens"]]), use_cache=False).logits[0,-2:]
    probs = logits.log_softmax(dim=-1)
    odds = (probs[:,info["A"]] - probs[:,info["B"]]).tolist()
print(json.dumps(dict(status="ok", torch=torch.__version__, transformers=transformers.__version__,
                      log_odds=odds), allow_nan=False))
"""
    env = dict(PATH=os.environ.get("PATH", ""), HOME=str(folder), HF_HUB_OFFLINE="1",
               TRANSFORMERS_OFFLINE="1", USE_TF="0", USE_FLAX="0", CUDA_VISIBLE_DEVICES="",
               OMP_NUM_THREADS="2", MKL_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2")
    try:
        proc = subprocess.run([sys.executable, "-B", "-c", code, str(folder)],
                              input=canonical(info), stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, env=env, timeout=180, check=True)
        return json.loads(proc.stdout.splitlines()[-1])
    except (IndexError, ValueError, subprocess.SubprocessError) as ex:
        return dict(status="unavailable", reason=type(ex).__name__)


def check_technical(w, ids, hidden, targets, trusted):
    np = w.np
    ref = reference(w, ids)
    compare = hidden @ targets.T
    expected = ref @ targets.T
    cosine = (np.sum(hidden * ref, axis=1) /
              (np.linalg.norm(hidden, axis=1) * np.linalg.norm(ref, axis=1)))
    delta = np.max(np.abs((compare[:, 0] - compare[:, 1]) - (expected[:, 0] - expected[:, 1])))
    print("Technical check", cosine.tolist(), "max log odds difference", float(delta), flush=True)
    require(np.min(cosine) >= .98 and delta <= 1.0, "float32 reference disagreement")
    if trusted["status"] == "ok":
        gap = np.max(np.abs(expected[:, 0] - expected[:, 1] - trusted["log_odds"]))
        require(gap <= .05, "Transformers reference disagreement")
    return dict(cpu=expected.tolist(), tpu=compare.tolist(), cosine=cosine.tolist(),
                max_odds_difference=float(delta), transformers=trusted)


def collect(study, spec, entry, root, folder, devices, jax, jnp, np, tokenizers, stop):
    family = entry["family"]
    print(timestamp(), "Checkpoint", family, flush=True)
    hashes = download(folder, entry)
    w = Weights(folder, np, jnp.bfloat16)
    rows, info = tokenize(tokenizers.Tokenizer.from_file(str(folder / "tokenizer.json")), study)
    targets = w.array(w.output)[[info["A"], info["B"]]].astype("float32")
    batch = len(devices) * study.get("batch_per_device", 4)
    width = ((max(map(len, rows)) + 127) // 128) * 128
    require(all(0 <= min(r) and max(r) < w.c["vocab_size"] for r in rows), "embedding index")
    print(timestamp(), family, "shape", batch, width, "rows", len(rows)-1, flush=True)
    trusted = trusted_reference(folder, info)
    print(timestamp(), family, "offline Transformers check", trusted["status"], flush=True)
    params, sharding = prepare(w, jax, jnp, devices)
    network = forward_fn(w, jax, jnp)

    def predict(chunk):
        inputs = np.zeros((batch, width), dtype=np.int32)
        lengths = np.full(batch, 2, dtype=np.int32)
        for j, row in enumerate(chunk):
            inputs[j, :len(row)] = row
            lengths[j] = len(row)
        result = network(params, jax.device_put(inputs, sharding), jax.device_put(lengths, sharding))
        ret = np.asarray(jax.device_get(result))[:len(chunk)]
        require(ret.shape == (len(chunk), 2, w.h) and np.isfinite(ret).all(), "hidden states")
        return ret

    art = predict(rows[:1])[0]
    check = check_technical(w, rows[0], art, targets, trusted)
    header = dict(study=spec, profile=entry, files=hashes, encoding=info, batch=batch, width=width,
                  technical=check, started=timestamp(), dtype="bfloat16", projection="float32")
    save(root / (family + ".json"), header)
    path = root / (family + ".jsonl.gz")
    done = 0
    with gzip.open(path, "xb", compresslevel=4) as out:
        for first in range(1, len(rows), batch):
            if time.monotonic() >= stop:
                break
            chunk = rows[first:first + batch]
            pairs = predict(chunk) @ targets.T
            require(np.isfinite(pairs).all(), "projection")
            for i, (ids, pair) in enumerate(zip(chunk, pairs, strict=True), first):
                uid, text = study["messages"][i - 1]
                record = dict(uid=uid, i=i, input_sha256=sha(text.encode()),
                              tokens_sha256=sha(canonical(ids)), n=len(ids),
                              bare=pair[0].tolist(), quoted=pair[1].tolist())
                out.write(canonical(record) + b"\n")
                done += 1
            if first == 1 or done % (batch * 20) == 0 or done == len(rows) - 1:
                out.flush()
                print(timestamp(), family, done, "of", len(rows) - 1, flush=True)
    return dict(n=done, digest=file_sha(path), header=file_sha(root / (family + ".json")),
                finished=timestamp())


def run(study):
    """Run on one Kaggle TPU host. Other hardware must not perform inference."""
    start = time.monotonic()
    validate(study)
    stop = start + study.get("seconds", 28800)
    spec = sha(canonical(study))
    root = Path("/kaggle/working/probe")
    root.mkdir(exist_ok=False)
    profiles, problems = {}, {}
    try:
        # Some Kaggle images contain CPU JAX but omit its matching TPU runtime.
        if importlib.util.find_spec("libtpu") is None:
            from importlib.metadata import version
            print("Checking TPU runtime for JAX",version("jax"),flush=True)
            subprocess.run([sys.executable,"-m","pip","install","--quiet","--only-binary=:all:",
                            "jax[tpu]=="+version("jax")],check=True,timeout=300)
        import jax
        import jax.numpy as jnp
        import numpy as np
        devices = jax.local_devices(backend="tpu")
        require(devices and jax.process_count("tpu") == 1, "single TPU host required")
        tokenizers = tokenizer_module()
        machine = dict(study=spec, python=sys.version.split()[0], jax=jax.__version__,
                       numpy=np.__version__, tokenizers=tokenizers.__version__, started=timestamp(),
                       devices=[dict(kind=d.device_kind, id=int(d.id)) for d in devices])
        save(root / "machine.json", machine)
        print(machine, flush=True)
        for entry in study["profiles"]:
            if time.monotonic() >= stop:
                break
            name = entry["family"]
            try:
                with tempfile.TemporaryDirectory(prefix="probe-") as folder:
                    require(shutil.disk_usage(folder).free >= 5 * 2**30, "temporary storage")
                    profiles[name] = collect(study, spec, entry, root, Path(folder), devices,
                                             jax, jnp, np, tokenizers, stop)
            except Exception as exc:
                problems[name] = type(exc).__name__
                print("Probe failed", name, type(exc).__name__, str(exc)[:280], flush=True)
            finally:
                jax.clear_caches()
                gc.collect()
    except Exception as exc:
        problems["setup"] = type(exc).__name__
        print("Setup failed", type(exc).__name__, str(exc)[:280], flush=True)
    result = dict(study=spec, profiles=profiles, error=problems, finished=timestamp(),
                  complete=(not problems and len(profiles) == len(study["profiles"]) and
                            all(info["n"] == len(study["messages"]) for info in profiles.values())))
    save(root / "outcome.json", result)
    print(result, flush=True)
    return result
