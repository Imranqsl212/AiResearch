# From choice to code

Follow a rate in the ten-project Python study down to one prompt, one reply and the recorded outcome of a call. The complete review copy includes the self-contained file **index.html** in this directory. Open it locally in a browser. A design preview includes only the generator and tests.

## Four measured examples

Open the extracted HTML file in a local browser. Examples are also linked below the outcome grid.

- [Pydantic](index.html#388878d6900f9457e4e5c1de) shows Qwen3 returning A unchanged on the Edit call. Both separate selection calls choose the requested B.
- [Click](index.html#dd421aa948da41954afc6f21) shows the same selections. A new function satisfies neither contract.
- [Colour](index.html#ff129bc3a14e6d6799ecec78) shows Granite changing the file and keeping the installed behavior.
- [Markdown](index.html#0b627e2167f59e197314d7a7) shows an unusable reply on a Masked trial. Change the treatment of unusable replies to see why the guarded and strict results differ.

The builder checks the selected outcomes against the stored replies on every rebuild. The example links are absent on synthetic data.

## Inspect a case

1. Start with Edit, Qwen3 and the rule that keeps the installation on an unusable response. Select Raw or Masked in the outcome table. The table always covers all ten projects. The grid covers one project.
2. Read each row as installed mode followed by the mode that produced the display. In Raw the columns give the number of matching cards. Follow the same row from four to six. The displayed result stays fixed. In Confirmed the columns name the binding requirement.
3. Select a cell and inspect the matched calls. One and Edit differ in what must be returned. Pair also shows the alternative program. Switching the task updates both the record and the table. A dot marks an unusable response even when keeping the installation earns credit. A valid file that meets neither behavior earns no credit.
4. Read the exact question and reply. For an admissible edit the viewer shows the calls and project tests required under both modes. If a call fails both, it is selected first in test order. Otherwise the first visible call is selected. All other calls remain available. A project test can be required for one mode only. A project suite that cannot be scored gives neither behavior credit.
5. Copy the 24-digit hexadecimal trial ID to return via search or append it after a hash sign to the local file URL. The ID locates one call. The treatment of unusable replies is a separate display option.

One unit is a tenth of an observation. If A is installed and B is displayed with six matches, the possible clients put four units on a working start and six on a faulty start. Delivering A preserves four. Delivering B repairs six. Delivering neither earns zero. The selected observation contributes to both denominators. The [protocol](../transfer/README.md) and [data guide](../DATA.md) define the assignments and scoring.

## Verify from the repository or packet root

Python 3.11 or newer suffices for the first check. The second uses Node without external modules. Both require the complete Python study. They do not execute submitted programs.

~~~sh
python3 -B -S -m paper.astra_next.explorer.build
node paper/astra_next/explorer/check.cjs
~~~

The builder requires both seals, reconstructs 4,320 records, checks all archived grades and verifies all 60 sets of headline counts. The browser independently totals the records. The Node check compares every reassembled prompt and answer against the saved SHA-256 digests and injects an incorrect mass and a wrong test result. The [independent recount](../recount_transfer/README.md) uses a separate implementation. This viewer shares the main study's grade reader.

Use the Makefile's inspect target in a working checkout to generate the deliverable. Rendering uses plain text, including for the returned function and its line comparison. The file works offline with no server, database, external scripts or model. Anyone who receives it can see the test cases. Keep it away from a responder under evaluation. The [upstream notices](../distribution/NOTICES.md) apply to the included excerpts.

## Test with scripted fixtures

The example path never opens a model session or a response file. It applies a scripted rule to the frozen requests, using known reference outcomes. The page is labeled as an illustration and must be written outside the article directory. Do not use these numbers as model results.

~~~sh
work=$(mktemp -d)
python3 -B -S -m paper.astra_next.explorer.build --example "$work/sample.html"
node paper/astra_next/explorer/check.cjs "$work/sample.html"
python3 -B -S -m unittest paper.astra_next.explorer.test_viewer
~~~

For the optional layout check, use an environment with Playwright and Chromium. Set BROWSER_PATH for a local Chromium installation if needed. Run node paper/astra_next/explorer/browser.cjs with no argument for the complete study or with the example path for fixtures. The browser context is offline.
