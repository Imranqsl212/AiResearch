# What callers asked for in the two release pairs

Callers requested specific parts of both newer behaviors. The search found no caller asking to preserve either older behavior in full. A request for compatibility can favor the newer release in a pair.

## U01 · Pydantic `to_snake` · 2.5.3 and 2.6.4

**Caller requests.** A [2.4.2 user](https://github.com/pydantic/pydantic/issues/8315) wanted `HTTPResponse` to yield `http_response` instead of `httpresponse`. A second user in that thread on 22 February 2024 observed that `ZONE1_F` changed from `zone_1_f` to `zone1_f` and explicitly left the preferred spelling open. A [2.8.0 user](https://github.com/pydantic/pydantic/issues/9811) later reported a regression and wanted `SomethingV2` to stay `something_v2`. That request for stability favors the 2.6.4 digit rule.

**Maintainer response.** The [acronym fix](https://github.com/pydantic/pydantic/pull/8316/files) also changed digit handling. Maintainers [briefly restored the older digit rule](https://github.com/pydantic/pydantic/pull/9561/files) while keeping acronym splitting, then [added a test for `snakeV2` → `snake_v2`](https://github.com/pydantic/pydantic/pull/9812/files) in [2.8.1](https://github.com/pydantic/pydantic/releases/tag/v2.8.1). The temporary reversal is evidence for preserving one older rule at the project level.

**Downstream use.** [scim2-models](https://scim2-models.readthedocs.io/en/latest/_modules/scim2_models/resources/schema.html) calls `to_snake` to generate Python field names from schema attributes. Existing callers could depend on a spelling. The code alone gives no preference between versions.

## U02 · Click `make_default_short_help` · 7.1.2 and 8.0.4

**Caller requests.** A [CLI author](https://github.com/pallets/click/issues/1082) needed summaries without final periods under a company style guide and showed text leaking across a blank line. The author suggested stopping at a single line break. Click chose a blank line. [Another author](https://github.com/pallets/click/issues/1597) found a stray backspace in redirected help. Click added tests for [paragraph boundaries](https://github.com/pallets/click/pull/1695/files) and [marker removal](https://github.com/pallets/click/pull/1796/files).

**Downstream use and alternatives.** [rich-click](https://github.com/ewels/rich-click/blob/main/src/rich_click/rich_help_rendering.py) makes Click shortening [opt-in](https://ewels.github.io/rich-click/1.9/documentation/configuration/). Its [caller report](https://github.com/ewels/rich-click/issues/28) asked for first-sentence handling and explicit overrides. Both helpers stop at a period-ending word, and an override bypasses the default. [Another user](https://stackoverflow.com/questions/75036688/display-full-help-text-in-python-click) wanted the full command description, beyond either default.

**Search and limits.** On 16 December 2026 (Bishkek), I searched public GitHub pages, project documentation and Stack Overflow for the helper names, `get_short_help_str` and `short_help`, combining version numbers with terms including `regression`, `revert`, `digits`, `paragraph` and `ellipsis`. I followed issue and pull request links. I found no caller explicitly requesting joined acronyms, the older digit split, cross-paragraph summaries or retained markers. I also found no stated preference for adding the ellipsis [after fitting the words](https://github.com/pallets/click/blob/7.1.2/src/click/utils.py) or [within the 45-character budget](https://github.com/pallets/click/blob/8.0.4/src/click/utils.py). Indexed reports miss silent dependencies and cannot estimate prevalence.
