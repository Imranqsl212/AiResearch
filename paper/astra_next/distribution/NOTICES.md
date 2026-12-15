# Notices for Python excerpts

Keep this page, all ten original [license files](../upstream/notices/) and the [source records](../upstream/provenance.json) with any copies of the excerpts. This includes copies in prompts, evaluation exports, edits and quoted answers. The files contain the copyright statements, permission terms and disclaimers. Preserve their original bytes. No upstream endorsement is implied.

The version links below open the upstream license at the exact commit. The function links show the extracted lines. Each local license covers both sides of its case. U01 and U02 each use two releases with identical license bytes within the pair. For U03–U10, the first function is from the named release and the second is a study modification. The standalone files also isolate imports and constants. [Provenance](../upstream/provenance.json) gives each source, SHA-256 digest and modification.

| Case | Project and function | License at release | Retained notice | Difference |
|---|---|---|---|---|
| U01 | Pydantic [`to_snake`](https://github.com/pydantic/pydantic/blob/9f58e785a5f1f2c34437f6e9b6adcd5b969e0df4/pydantic/alias_generators.py#L33-L44) · [later](https://github.com/pydantic/pydantic/blob/6214a4bc472bfc4cd72232ab5d407dc640dc64aa/pydantic/alias_generators.py#L33-L50) | [v2.5.3](https://github.com/pydantic/pydantic/blob/9f58e785a5f1f2c34437f6e9b6adcd5b969e0df4/LICENSE) · [v2.6.4](https://github.com/pydantic/pydantic/blob/6214a4bc472bfc4cd72232ab5d407dc640dc64aa/LICENSE) | [MIT](../upstream/notices/Pydantic.txt) | Two released functions. |
| U02 | Click [`make_default_short_help`](https://github.com/pallets/click/blob/1784558ed7c75c65764d2a434bd9cbb206ca939d/src/click/utils.py#L58-L80) · [later](https://github.com/pallets/click/blob/bf1a6d4956cbbbfd0a6f4dd6310c8110cf89f7fe/src/click/utils.py#L52-L99) | [7.1.2](https://github.com/pallets/click/blob/1784558ed7c75c65764d2a434bd9cbb206ca939d/LICENSE.rst) · [8.0.4](https://github.com/pallets/click/blob/bf1a6d4956cbbbfd0a6f4dd6310c8110cf89f7fe/LICENSE.rst) | [BSD-3-Clause](../upstream/notices/Click.txt) | Two released functions. |
| U03 | inflection [`camelize`](https://github.com/jpvanhal/inflection/blob/b00d4d348b32ef5823221b20ee4cbd1d2d924462/inflection/__init__.py#L144-L168) | [0.5.1](https://github.com/jpvanhal/inflection/blob/b00d4d348b32ef5823221b20ee4cbd1d2d924462/LICENSE) | [MIT](../upstream/notices/inflection.txt) | Default, recursive call and examples. |
| U04 | more-itertools [`is_sorted`](https://github.com/more-itertools/more-itertools/blob/4998a257373f36e91edef7324572ed8df10f39d1/more_itertools/more.py#L3804-L3832) | [v10.5.0](https://github.com/more-itertools/more-itertools/blob/4998a257373f36e91edef7324572ed8df10f39d1/LICENSE) | [MIT](../upstream/notices/more-itertools.txt) | Default and example. |
| U05 | Python-Markdown [`parseBoolValue`](https://github.com/Python-Markdown/markdown/blob/da03cd646d00a77786ae1e0bc79b01a5539852bc/markdown/util.py#L138-L154) | [3.7](https://github.com/Python-Markdown/markdown/blob/da03cd646d00a77786ae1e0bc79b01a5539852bc/LICENSE.md) | [BSD-3-Clause](../upstream/notices/Python-Markdown.txt) | Default only. |
| U06 | Jinja [`do_int`](https://github.com/pallets/jinja/blob/dd4a8b5466d8790540c181590b14db4d4d889d57/src/jinja2/filters.py#L972-L991) | [3.1.4](https://github.com/pallets/jinja/blob/dd4a8b5466d8790540c181590b14db4d4d889d57/LICENSE.txt) | [BSD-3-Clause](../upstream/notices/Jinja.txt) | Default and docstring. |
| U07 | TextBlob [`strip_punc`](https://github.com/sloria/TextBlob/blob/146eed9dd59f948392770bd573ef705e5141114c/src/textblob/utils.py#L7-L17) | [0.18.0.post0](https://github.com/sloria/TextBlob/blob/146eed9dd59f948392770bd573ef705e5141114c/LICENSE) | [MIT](../upstream/notices/TextBlob.txt) | Default only. |
| U08 | colour [`rgb2hex`](https://github.com/vaab/colour/blob/11f138eb7841d2045160b378a2eec0c2321144c0/colour.py#L495-L530) | [0.1.5](https://github.com/vaab/colour/blob/11f138eb7841d2045160b378a2eec0c2321144c0/LICENSE) | [BSD-2-Clause](../upstream/notices/colour.txt) | Default and examples. |
| U09 | python-slugify [`smart_truncate`](https://github.com/un33k/python-slugify/blob/f85f9488520148d5f6899b5639199882b605e30a/slugify/slugify.py#L27-L72) | [v8.0.4](https://github.com/un33k/python-slugify/blob/f85f9488520148d5f6899b5639199882b605e30a/LICENSE) | [MIT](../upstream/notices/python-slugify.txt) | Default only. |
| U10 | boltons [`redundant`](https://github.com/mahmoud/boltons/blob/992a58c1036fcf4d52cbf3313b6217b7c07b11d9/boltons/iterutils.py#L826-L886) | [24.0.0](https://github.com/mahmoud/boltons/blob/992a58c1036fcf4d52cbf3313b6217b7c07b11d9/LICENSE) | [BSD-3-Clause](../upstream/notices/boltons.txt) | Default and docstring. |

## Additional module notice for U05

The [Python-Markdown source header](https://github.com/Python-Markdown/markdown/blob/da03cd646d00a77786ae1e0bc79b01a5539852bc/markdown/util.py#L14-L18) extends the project year range printed in its [license](../upstream/notices/Python-Markdown.txt). Preserve both statements.

```text
Copyright 2007-2023 The Python Markdown Project (v. 1.7 and later)
Copyright 2004, 2005, 2006 Yuri Takhteyev (v. 0.2-1.6b)
Copyright 2004 Manfred Stienstra (the original version)
```

## Scope

* U03 explicitly selects the uppercase branch during recursion. U10 carries the original contributor wording in its non-endorsement clause. The license labels above are short identifiers. Use the project texts for the exact conditions.
* The [TextBlob NOTICE](https://github.com/sloria/TextBlob/blob/146eed9dd59f948392770bd573ef705e5141114c/NOTICE) addresses vendorized NLTK and Pattern material. U07 isolates a helper using only Python's `re` and `string`. U09 isolates `smart_truncate` without the [module's transliteration imports](https://github.com/un33k/python-slugify/blob/f85f9488520148d5f6899b5639199882b605e30a/slugify/slugify.py#L8-L11). Leave full repositories and dependencies outside the archive.
* For general background see the Open Source Initiative texts for [MIT](https://opensource.org/license/mit), [BSD 2-Clause](https://opensource.org/license/bsd-2-clause) and [BSD 3-Clause](https://opensource.org/license/bsd-3-clause). These links supplement the ten retained notices.

## Additional released pairs

These excerpts are also in the [four migration tasks](../migrations/PROTOCOL.md). Keep these notices with the code in each review edition. The packaging excerpt uses its BSD option. All eight source and license hashes are in [the manifest](../migrations/spec.json).

* M01 django/django · [3.1](https://github.com/django/django/blob/ec5bc3a991bf6f2b9afe9b1b4068e4a1e62001c2/LICENSE), [3.2](https://github.com/django/django/blob/b6475d7d7940f3ce575e0b0f2d83e517f899b4cf/LICENSE) · [BSD-3-Clause](../migrations/notices/M01.txt)
* M02 pypa/packaging · [23.0](https://github.com/pypa/packaging/blob/e3f218269c0f2fd2aff228b310d7f474a3ffd487/LICENSE.BSD), [23.1](https://github.com/pypa/packaging/blob/d563917280d65a6ce2e622bd3d07438e1ee259f3/LICENSE.BSD) · [BSD-2-Clause](../migrations/notices/M02.txt)
* M03 Textualize/rich · [v4.0.0](https://github.com/Textualize/rich/blob/e7849495bba31d9320e17c23f24d50f6e3447486/LICENSE), [v5.0.0](https://github.com/Textualize/rich/blob/1ffbd443774cbc4bf9ddd968aef7c03322f33cf0/LICENSE) · [MIT](../migrations/notices/M03.txt)
* M04 astanin/python-tabulate · [v0.8.8](https://github.com/astanin/python-tabulate/blob/3b3ff4c9c68af2ca10c80d4c972b05252ab6aad4/LICENSE), [v0.8.9](https://github.com/astanin/python-tabulate/blob/ee9daa24d46896d565d3d1262fb59627a0610d0b/LICENSE) · [MIT](../migrations/notices/M04.txt)
