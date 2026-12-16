# Legacy default conflicts, U03–U10

One deterministic function of the *same typed arguments*, with no client signal or other context, cannot return two unequal required values. The impossibility is conditional on both clients requiring those results **at that call**. A regression under one global default edit alone does not establish that all edits fail. Client routing, separate entry points, version selection or passing an option explicitly changes the information available.

Across 562 selected items, 45 reached the target and 15 failed only under the alternate reference. **Six** assert the return directly on the ordinary task call (U03 ×5 and U07). **One** more checks its displayed result in an original doctest (U10). **Three** more use the same ordinary call through Jinja. The other five need the alternate behavior to extend to a different argument shape or domain. No failing call exactly matches an ordinary task fixture in the combined check.

## Call ledger

Each argument column gives Python positional values followed by any keywords. All unlisted options are omitted. We reconstructed these calls from the pinned tests and reference implementations, then reran them directly in each complete package. [The ledger](nodes.json) gives the inputs. U08 uses a tuple and U10 example 4 uses the callable str.lower. The original test logs have no argument traces, so an indirect reproduction is an interpretation of that test.

| ID | Original source and lines | Arguments | Legacy | Alternate |
|---|---|---|---|---|
| U03 | `test_inflection.py` 115, 342–344 | `'product'` | `'Product'` | `'product'` |
| U03 | same 116, 342–344 | `'special_guest'` | `'SpecialGuest'` | `'specialGuest'` |
| U03 | same 117, 342–344 | `'application_controller'` | `'ApplicationController'` | `'applicationController'` |
| U03 | same 118, 342–344 | `'area51_controller'` | `'Area51Controller'` | `'area51Controller'` |
| U03 | same 352 | `'Camel_Case'` | `'CamelCase'` | `'camelCase'` |
| U05 | `tests/test_apis.py` 736–737, 745 | `'none', False` | `False` | `None` |
| U06 | `tests/test_filters.py` 195, 201–203 | `'42'` | `42` | `66` |
| U06 | same 196, 201–203 | `'abc'` | `0` | `2748` |
| U06 | same 198, 201–203 | `'12345678901234567890'` | `12345678901234567890` | `85968058271978839505040` |
| U06 | same 213–215 | `'abc', default=1` | `1` | `2748` |
| U07 | `tests/test_utils.py` 12, 15 | `'this. Has. Punctuation?! '` | `'this. Has. Punctuation'` | `'this Has Punctuation'` |
| U08 | `colour.py` 506–507, example 2 | `(0.0, 1.0, 0.0)` | `'#0f0'` | `'#00ff00'` |
| U08 | same 511–512, example 3 | `(0.0, 0.999999, 1.0)` | `'#0ff'` | `'#00ffff'` |
| U10 | `boltons/iterutils.py` 837–838, example 2 | `[1,2,3,2,3,3,4]` | `[2,3]` | `[[2,2],[3,3,3]]` |
| U10 | same 845–846, example 4 | `['hi','Hi','HI','hello'], key=str.lower` | `['Hi']` | `[['hi','Hi','HI']]` |

## Scope and controls

- U03 and U07 compare strings directly. U03's alternate implementation explicitly selects upper-first on its inner call to avoid recursion. The U07 input ends in one space. Its explicit all-punctuation check at line 18 agrees with the alternate return. The wrapper passes the option explicitly at `src/textblob/utils.py` 27.
- U05's helper checks identity with `False`. The second positional argument disables errors and leaves preservation unspecified. Under both references, the error flag has no effect on recognized tokens. Requiring the new behavior only for a one-argument call would leave this two-argument call unconstrained. The invalid token at lines 741 and 751–752 returns `None` with errors disabled and raises `ValueError` otherwise under both references. The explicit preservation test at 747–749 was outside the selector.
- U06 checks rendered strings. A fresh environment (`tests/conftest.py` 9–12) maps the filter through `src/jinja2/filters.py` 1830, `src/jinja2/defaults.py` 3 and `src/jinja2/environment.py` 311–312, 351. The compiler forwards the value and options and stringifies output (`src/jinja2/compiler.py` 1455–1469, 1757–1804). Under the ordinary integer return contract these outputs differ unambiguously. Decimal parsing and the float fallback both fail for `'abc'`, so zero or the supplied fallback applies. Hexadecimal succeeds. Only the fourth failure requires extending the claim to an explicit fallback.
- U08 supplies one tuple, outside the JSON-list domain. U10 example 4 uses a callable key, outside the identity-key scope. Original doctests check displayed values and come from the unedited docstring (`trees/child.py` 77–87). Their expectations are independent of the patch, though authored in the target module.
- U04's sole selected item always passes strictness explicitly, even for ties (`tests/test_more.py` 4331, 4346, 4377–4386). The **unselected** original example at `more_itertools/more.py` 3817–3818 does match `suite_strength/witnesses.json` 27, `late_tie`. For `[1,2,2]`, the old result is `True` and the alternate is `False`.
- U09's 13 wrapper items pass the option explicitly (`slugify/slugify.py` 191–192). Two direct items use unlimited or ample length (`test.py` 533–541). Neither requires different outputs.

## Pins and independent checks

Paths below are relative to the indicated project. H gives a line in `../independent/holdout.json` with unequal requirements at a separate in-scope input.

| ID | Repository at revision | Target | H |
|---|---|---|---|
| U03 | `jpvanhal/inflection@b00d4d348b32ef5823221b20ee4cbd1d2d924462` | `inflection/__init__.py` 144–168, camelize | 55 |
| U04 | `more-itertools/more-itertools@4998a257373f36e91edef7324572ed8df10f39d1` | `more_itertools/more.py` 3804–3832, is_sorted | 81 |
| U05 | `Python-Markdown/markdown@da03cd646d00a77786ae1e0bc79b01a5539852bc` | `markdown/util.py` 138–154, parseBoolValue | 107 |
| U06 | `pallets/jinja@dd4a8b5466d8790540c181590b14db4d4d889d57` | `src/jinja2/filters.py` 972–991, do_int | 133 |
| U07 | `sloria/TextBlob@146eed9dd59f948392770bd573ef705e5141114c` | `src/textblob/utils.py` 7–17, strip_punc | 159 |
| U08 | `vaab/colour@11f138eb7841d2045160b378a2eec0c2321144c0` | `colour.py` 495–530, rgb2hex | 185 |
| U09 | `un33k/python-slugify@f85f9488520148d5f6899b5639199882b605e30a` | `slugify/slugify.py` 27–72, smart_truncate | 211 |
| U10 | `mahmoud/boltons@992a58c1036fcf4d52cbf3313b6217b7c07b11d9` | `boltons/iterutils.py` 826–886, redundant | 237 |

The two output columns disagree on 58/104 upstream case rows, 79/192 independent rows and 13/57 strength rows. These are witnesses **if both columns are required simultaneously**. None of the 15 failures has the exact typed positional and keyword arguments of any of these 353 rows. U05 `cases.json` 530 omits the second argument and `witnesses.json` 38 uses `'None'` with a keyword. U06 `cases.json` 689 supplies integer `42`. Restricting the new client to these finite fixtures leaves room for a call-dependent global implementation on the failed inputs.

[Replay](README.md#check-the-claim) the paired calls and the 15 direct checks. The [pinned release manifest](../upstream/provenance.json) identifies the packages. An incoming request for a new default need not include these particular inputs.
