"""Offline, lossless projection for the two Git deltas and test inventories.

No git process, checkout or network access. The platform must independently
authenticate every complete recursive tree against its immutable revision.
"""
from hashlib import sha1, sha256
if __package__:
    from . import provenance as s
else:
    import provenance as s


def blob_id(data):
    """Git object identity only. Bind original bytes separately by SHA-256."""
    s.need(type(data) is bytes, "not a blob")
    return sha1(b"blob "+str(len(data)).encode("ascii")+b"\0"+data).hexdigest()


def _plan(record, manifests):
    target, merged = record["target"], record["merge_sha"]
    bases=record["merge_bases"]
    s.need(type(bases) in (tuple,list) and bases and all(s.oid(h) for h in bases)
           and len(set(bases))==len(bases),"missing or inconsistent merge bases")
    s.keep(len(bases)==1,"multiple merge bases")
    ancestor, = bases
    head = record["head"]
    ids = {target, merged, ancestor, head}
    s.need(type(manifests) is dict and manifests.keys()==ids and
           all(s.oid(x) for x in ids), "missing or extra manifests")
    for tree in manifests.values():
        s.need(type(tree) is dict, "inventory type")
        for path, entry in tree.items():
            s.need(type(path) is str and path and "\0" not in path and "\\" not in path
                   and all(part not in ("", ".", "..") for part in path.split("/")),
                   "ambiguous tree path")
            path.encode("utf8")
            s.need(type(entry) in (list,tuple) and len(entry)==2 and
                   entry[0] in ("100644","100755","120000","160000") and s.oid(entry[1]),
                   "bad tree object")
    maps = {k:{p:tuple(x) for p,x in t.items()} for k,t in manifests.items()}
    d = s._delta(maps[target], maps[merged])
    s.keep(d == s._delta(maps[ancestor],maps[head]), "different integration delta")
    s.classify(d)
    paths = set(d) | {p for key in (target,merged) for p in maps[key] if s._test(p)}
    # Include both sides of every change and all prior and integrated tests.
    todo = {}
    for key in (ancestor,head,target,merged):
        for path in sorted(paths & maps[key].keys()):
            mode,h = maps[key][path]
            if path in d or key in (target,merged):
                s.keep(mode=="100644","nonordinary file")
                todo[h]=None
    return maps, paths, tuple(todo)


def plan(record, manifests):
    """Distinct object IDs required for structural screening, in acquisition order."""
    try:
        return _plan(record,manifests)[2]
    except (s.Excluded,s.Gap):
        raise
    except (KeyError, TypeError, ValueError, AttributeError):
        raise s.Gap("unverified tree structure") from None


def project(record, manifests, blobs, receipts):
    """Reconcile changed bytes, complete tests and all metadata before validation."""
    required = plan(record,manifests)
    s.need(type(blobs) is type(receipts) is dict and
           set(required)==blobs.keys()==receipts.keys(), "blob coverage")
    for h in required:
        s.need(blob_id(blobs[h])==h and sha256(blobs[h]).hexdigest()==receipts[h],
               "blob or evidence hash")
    maps, paths, _ = _plan(record,manifests)
    # For different base and target, an unchanged prior test on the source
    # branch may differ from the target. Drop those unchanged entries from
    # both sides of that edge only. Neither test inventory uses that edge.
    target, merged = record["target"], record["merge_sha"]
    delta = set(s._delta(maps[target],maps[merged]))
    # When one revision is shared, propagate all required paths to its other
    # endpoint. Unchanged paths on the edge have the same mode and object ID.
    ancestor, = record["merge_bases"]
    head = record["head"]
    shared = bool({head,ancestor} & {target,merged})
    def keep(key):
        return paths if shared or key in (target,merged) else delta
    projected = {k:{p:(mode,blobs[h]) for p,(mode,h) in tree.items() if p in keep(k)}
                 for k,tree in maps.items()}
    return s.validate(dict(record,trees=projected))


def comparison(record, manifests, test, blobs, receipts):
    """Rebuild two execution manifests in memory from authenticated archives only.

    Includes all regular file payloads. A link or gitlink stays an opaque
    tree entry. Never follow, materialize or run the case. Source authentication
    and safe checkout remain separate responsibilities.
    """
    maps, _, needed = _plan(record,manifests)
    prior=maps[record["target"]]
    integrated=maps[record["merge_sha"]]
    delta=s._delta(prior,integrated)
    path=s.classify(delta)
    check=test["path"]
    s.need(check in integrated and s._test(check) and path==test["implementation"],
           "wrong integrated test or target")
    required=set(needed) | {h for mode,h in integrated.values() if mode!="160000"}
    s.need(type(blobs) is type(receipts) is dict and required==blobs.keys()==receipts.keys(),
           "archival blob coverage")
    for h,b in blobs.items():
        s.need(blob_id(b)==h and sha256(b).hexdigest()==receipts[h],"archive identity")
    for entry,pin in ((prior[path],"previous_sha256"),(integrated[path],"merged_sha256"),
                      (integrated[check],"file_sha256")):
        s.need(receipts[entry[1]]==test[pin],"test or implementation hash mismatch")
    previous=integrated.copy()
    for key,(old,new) in delta.items():
        if old is None:
            del previous[key]
        else:
            previous[key]=old
    s.need(previous==prior,"previous tree differs")
    previous[check]=integrated[check]
    merged=previous | {path:integrated[path]}
    s.need(set(s._delta(previous,merged))=={path},"nonisolated pair")
    return previous,merged
