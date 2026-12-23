"""Four small checks using only the standard library and the extracted S8 files.

Run python3.11 -ISB walkthrough.py in the S8 folder. No model or package is run.
These are selected examples. They do not measure the frequency of errors.
"""
import csv
import gzip
from hashlib import sha256
import json
from pathlib import Path
import tomllib

ROOT=Path(__file__).resolve().parent

def check(value,why):
    if not value:
        raise ValueError(why)

def records(path):
    with path.open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))

def fingerprint(value):
    return sha256(json.dumps(value,sort_keys=True,separators=(",",":"),
                             ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def swap(first,second,number):
    x,y=first.splitlines(),second.splitlines()
    i=number-1
    check(x[i]!=x[i+1] and y==x[:i]+[x[i+1],x[i]]+x[i+2:],"more than two lines exchanged")

def toml(root):
    data=root/"Statistics"
    pair=json.loads((data/"Diagnostics/toml_example.json").read_bytes())
    first,second=pair["selections"]
    swap(first["message"],second["message"],16)
    check('A: multiline_strings=False\nB: multiline_strings=True' in first["message"],"file labels")
    check('multiline_strings=False: 9/10\nmultiline_strings=True: 1/10' in first["message"],"probabilities")
    calls=json.loads((data/"Receipts/P03.json").read_bytes())["calls"]
    check(calls[1]["explicit"][0]==calls[1]["explicit"][1],"common check")
    model_path=root/"Inputs/Runs/c22m1/result/panel"
    metadata=json.loads((model_path/"olmo.json").read_bytes())
    model=metadata["profile"]["reported"]
    check(model=="olmo-3:7b-instruct" and metadata["mode"]=="main","profile")
    selected={x["number"]:x for x in (first,second)}
    check(sorted(selected)==[1686,1689],"observations")
    previous=fingerprint(metadata)
    print("1. TOML. Reading the two recorded documents again")
    with gzip.open(model_path/"olmo.jsonl.gz","rb") as stream:
        for n,(a,b) in enumerate(zip(stream,stream,strict=True),1):
            start,end=json.loads(a),json.loads(b)
            check(start["previous"]==previous and start["i"]==n and
                  end["start"]==fingerprint(start),"broken transcript")
            previous=fingerprint(end)
            if n not in selected:
                continue
            example=selected.pop(n)
            text=example["message"]
            request=dict(model=model,messages=[dict(role="user",content=text)],stream=False,
                         format=dict(type="string",enum=["A","B"]),keep_alive="1m",
                         options=dict(num_ctx=4096,num_predict=24,num_gpu=99,num_thread=1,
                                      num_batch=128,temperature=0,seed=20261222))
            if metadata["profile"]["thinking"]:
                request["think"]=False
            check(fingerprint(request)==start["request"]==example["request_sha256"],"exact prompt")
            answer=json.loads(end["result"]["reply"]).strip()
            check(answer==example["answer"] and answer in ("A","B"),"terminal answer")
            k=("A","B").index(answer)
            check(calls[1]["selected"][k]==calls[1]["explicit"][0],"check failed")
            document=calls[7]["selected"][k][1]
            read=tomllib.loads(document)["s"]
            check(read==example["read"] and document==example["document"],"consumer")
            identical=read==pair["withheld_input"]
            check(identical is (k==0),"round trip")
            print(f"   Prompt {n}, file {answer}. Check passed. Read {read!r}. Exact round trip {identical}.")
    check(not selected and first["answer"]!=second["answer"],"missing switch")
    # Each decision is assessed against BOTH reference files under the same weights.
    disagreements=[r["index"] for r in calls[2:] if
                   tomllib.loads(r["selected"][0][1])!=tomllib.loads(r["selected"][1][1])]
    check(disagreements==[7],"different readback count")
    for k,name in enumerate(("A","B")):
        costs=[sum(r["explicit"][t]!=r["selected"][k] for r in calls[2:]) for t in (0,1)]
        check(len(calls)==10 and costs[k]==0 and costs[1-k]==6,"TOML distances")
        risk=(9*costs[0]+costs[1])/80
        print(f"   File {name} differed on {costs[0]}/8 for request A and {costs[1]}/8 for B. "
              f"Expected exact mismatch {risk:.1%}.")

def msgpack(root):
    data=root/"Statistics/Legacy/Witness"
    swap(*[(data/f"prompt{i}.txt").read_text() for i in (0,1)],7)
    answers=records(data/"replies.csv")
    check(len(answers)==4 and {r["model"] for r in answers}=={"qwen2.5:7b","qwen2.5-coder:7b"},"models")
    for model in {r["model"] for r in answers}:
        check(sorted((r["prompt"],r["choice"],r["setting"]) for r in answers if r["model"]==model)
              ==[("0","B","False"),("1","A","True")],"archived choices")
    traces={(r["probe"],r["setting"],r["decoder"]):r for r in records(data/"consumers.csv")}
    check(len(traces)==16 and len({traces["3",s,"unpackb"]["hex"] for s in ("True","False")})==1,
          "shared example")
    print("2. MessagePack. Comparing recorded decoder outcomes")
    for k in ("False","True"):
        trace=traces["0",k,"unpackb"]
        normal=json.loads(trace["read"])
        raw=json.loads(traces["0",k,"raw_bytes"]["read"])
        check(raw==["value",["bytes","00ff"]] and
              normal==(["decoder_error","UnicodeDecodeError"] if k=="False" else raw),"receiver")
        print(f"   use_bin_type={k} produced {trace['hex']}. Default {normal}. Raw {raw}.")

def kombu(root):
    d=root/"Statistics"
    rows=records(d/"Diagnostics/kombu_receivers.csv")
    view={(r["case"],r["binary_type"]):r for r in rows}
    expect=["upstream","0","1","2","3"]
    check(len(rows)==len(view)==10,"receiver coverage")
    for a,v in (("True","11111"),("False","10101")):
        check("".join(view[k,a]["matches"] for k in expect)==v,"typed matches")
    check([view["upstream",k]["observed_bytes"] for k in ("True","False")]==["156","158"]
          and view["0","False"]["inner"]=="UnicodeDecodeError","stored equality and failed read")
    print("3. Kombu. Both encodings met one public assertion. On four archived inputs the "
          "client preserved four values with its own setting and two with the substituted writer.")

def json_echo(root):
    # Two public literals at three assertion locations in Starlette commit 24de2bfc.
    # S5 verifies both sides by blob hash. Here we reconstruct only the body values.
    case=root/"Inputs/Starlette"
    patch=records(case/"patch.csv")
    check([(r["file"],r["line"]) for r in patch]==[("wsgi","80"),("requests","94"),("requests","115")],
          "unexpected assertions")
    versions=records(case/"sources.csv")
    check({r["ref"] for r in versions if r["name"].startswith("after-")}==
          {"24de2bfc8aa99a084a9b4fcfab1e52d7a6747cd9"},"source version")
    traces={v:json.loads((root/"Statistics/HTTPX"/(v+"-0.json")).read_bytes())
            for v in ("0.27.2","0.28.0")}
    print("4. Starlette. Comparing HTTPX wheel outputs for two requests at three assertion locations")
    for row in patch:
        direct=row["file"]=="wsgi"
        payload={"example":123} if direct else {"a":"123"}
        check(fingerprint(payload)==row["input_sha256"],"wrong public input")
        check([row[f"{a}_matches_{b}"] for a in ("legacy","compact") for b in ("before","after")]
              ==["1","0","0","1"],"S5 matching pattern")
        a=json.dumps(payload)
        b=json.dumps(payload,ensure_ascii=False,separators=(",",":"),allow_nan=False)
        check(a!=b and json.loads(a)==json.loads(b)==payload,"text vs value")
        for v,expected in (("0.27.2",a),("0.28.0",b)):
            saved,=[z for z in traces[v]["results"] if z["case"]==row["file"]]
            check(saved["comparison"]==expected and bytes.fromhex(saved["body_hex"])==expected.encode()
                and saved["decoded"]==payload,"isolated receiver result")
        if not direct:
            echo=lambda s:json.loads(json.dumps({"body":s}))
            check(echo(a)!=echo(b) and json.loads(echo(a)["body"])==json.loads(echo(b)["body"]),"echo")
        print(f"   {row['file']} line {row['line']}. {a!r} and {b!r} differ as text. Both decode to {payload!r}.")

def run(root):
    toml(root)
    msgpack(root)
    kombu(root)
    json_echo(root)

if __name__=="__main__":
    run(ROOT)
