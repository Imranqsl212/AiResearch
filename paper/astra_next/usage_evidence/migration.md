# Who wanted the four changes?

We found no case where downstream users explicitly requested both versions of a rule under comparable conditions. On 15 December 2026 (UTC) we checked the [four release pairs](../migrations/spec.json) against release notes and tests, then searched the web and public GitHub issues, pull requests and commits by function, version and terms below. We distinguish requests and deliberate dependency changes from examples of use. Upstream tests establish behavior.

## M01 · Django 3.1 to 3.2

The reporter in [Django ticket 28694](https://code.djangoproject.com/ticket/28694) wanted leading underscores and a trailing dash removed. [Django accepted the change](https://github.com/django/django/pull/12983). [tosixinch adopted the trimming rule](https://github.com/openandclose/tosixinch/commit/5ae3a38d6e48c884b0ee681cdc1c836381f8a62c) in its own ASCII copy of `slugify`. [Zulip documented retaining punctuation](https://github.com/zulip/zulip/commit/6a8586e9891de60151f286df80ba1b9e1a993243) in a separate filename sanitizer. Searches for `Django 3.2`, `trailing`, `underscores` and `old slugs` found no request to preserve 3.1 slug generation for stored URLs.

## M02 · packaging 23.0 to 23.1

An [Isilon OneFS user](https://github.com/pypa/packaging/issues/652#issuecomment-1371545876) traced a rejected PyYAML wheel to `isilon onefs` versus `isilon_onefs`. The same contributor proposed [normalization in packaging](https://github.com/pypa/packaging/pull/620) and [a matching wheel change with a build test](https://github.com/pypa/wheel/commit/bd02d4cfef1a0386a7e11f40325932cf5b4b932e). A reviewer [suggested accepting spaces](https://github.com/pypa/wheel/pull/491#issuecomment-1400851413) without citing an existing dependency. The [author of a conflicting upstream test](https://github.com/pypa/packaging/issues/652#issuecomment-1404579802) said the spaces were incidental. Searches for both spellings and inventory labels found no request to preserve spaces for matching saved tags.

## M03 · Rich 4.0.0 to 5.0.0

Before [Rich changed its markup grammar](https://github.com/Textualize/rich/commit/7da3ee629952ad9f286e24f52395338759acc73e), a Panel user [confirmed that doubling both brackets worked](https://github.com/Textualize/rich/issues/120#issuecomment-648904468). A [Rich 9.5.1 user](https://github.com/Textualize/rich/issues/878) reported that a backslash before the opening bracket worked for a literal tag. These examples show both syntaxes in use across releases. The [4.0.0 report of disappearing lists](https://github.com/Textualize/rich/issues/179) concerns visible output. Searches for `rich.markup.escape`, `doubling`, `brackets` and `5.0.0` found no request to retain the old encoding after upgrading or to switch the encoder specifically.

## M04 · tabulate 0.8.8 to 0.8.9

[PR 51](https://github.com/astanin/python-tabulate/pull/51) added comma recognition to align numeric inputs after `floatfmt` inserted thousands separators. Users supplying strings already containing commas [reported conversion failures in 0.8.8](https://github.com/astanin/python-tabulate/issues/110). [The oscovida project pinned tabulate below 0.8.8](https://github.com/oscovida/oscovida/commit/27bec63171d67949ebddd3a9f7479c5026fdeaf8) pending the [rollback](https://github.com/astanin/python-tabulate/pull/111). Searches for `_isnumber`, `comma`, `alignment` and both versions found no request to keep deleting every comma for numeric detection after the rollback or to protect identifiers specifically.

These selective searches cannot establish how common the [proposed uses](../migration_scout/README.md) are or rule out unreported needs.
