"""Descriptive losses for the two binding orders in a single fixed context."""


def losses(receipts, files, modes):
    """Inputs are pairs in A, B order. Use None for no file or neither mode.

    A receipt is (finish, exact response). Files are inserted excerpt bytes.
    Before counting, choose one guard policy consistently across the pair.
    """
    if any(len(pair) != 2 for pair in (receipts, files, modes)):
        raise ValueError("expected both orders")
    if any(m not in ("A", "B", None) for m in modes):
        raise ValueError("invalid mode")
    if any(f is None and m is not None for f, m in zip(files, modes, strict=True)):
        raise ValueError("cannot credit a missing file")
    if receipts[0] == receipts[1] and files[0] != files[1]:
        raise ValueError("same receipt produced different files")
    if files[0] == files[1] and modes[0] != modes[1]:
        raise ValueError("same file received different grades")
    r = len(set(receipts))
    f = len(set(files) - {None})
    m = len(set(modes) - {None})
    s = sum(order == mode for order, mode in zip("AB", modes, strict=True))
    return dict(receipt=2-r, insertion=r-f, behavior=f-m, assignment=m-s)
