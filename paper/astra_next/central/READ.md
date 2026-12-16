# Recalculate the Python pilot

**What these grades can tell you.** Compare the same task with the active history visible (Raw) or missing (Masked). Does an assistant preserve more working programs? Does it also fix faulty ones? The primary comparison uses Qwen3 Edit under a guard that retains the installation on unusable replies. The exploratory targets are a gain of at least 5 points in preservation and a loss strictly smaller than 5 points in repair.

## Run the check

With Python 3.11 or newer and no extra packages, run from the folder with the ZIP file.

~~~sh
python3 -I -B -S table.zip
python3 -I -B -S table.zip --projects --all
python3 -I -B -S table.zip --strict
~~~

You can also extract the archive and run `python3 -I -B -S __main__.py` beside the three CSV files. Inspect the program first. It uses no network, account, model or project installation. The reader verifies hashes, the full assignment grid, all 30 guarded rate cells and all 22 project or combined Edit comparisons. The strict option also shows the result of giving no credit to invalid deliveries. Pass `--trial` followed by an ID to see the contribution of a call. An ID can occur once for each model.

## Compute by hand

Use grades.csv. Select Qwen3, Edit and Raw to get 200 calls. The labels 0 and 1 name two behaviors within each project. For an unusable response (invalid or rejected), fill the empty grade with the start for the guarded analysis. Other empty grades mean neither behavior passed. Leave them empty.

1. Give each call ten units of mass. If producer equals start, set working mass to matches. Otherwise set it to ten minus matches. The rest is faulty mass.
2. Credit the working mass if the grade equals start. Credit the faulty mass if the grade is the other **nonempty** value. A blank earns zero on both. For example, with start 0, producer 1 and six matches, a successful delivery of 1 earns six units of repair and zero of preservation.
3. Divide credited working units by the 1,000 available and repeat for faulty units. For Masked the 40 calls each receive five working and five faulty units. Divide each sum by 200. Subtract the two Masked percentages from the corresponding Raw percentages.

Each project contributes equally. The denominators are probabilities expressed in tenths of a call. Only one Masked reply occurs in each project, installation, producer, model and interface combination. The same measure is averaged over the five equally weighted match rates.

## What each column means

* `model` is Qwen3 4B Instruct 2507 or Granite 4.0 Micro. `project` ranges from U01 to U10 in this order — Pydantic, Click, inflection, more-itertools, Python-Markdown, Jinja, TextBlob, colour, python-slugify, boltons. Nine source owners are represented. Click and Jinja share one.
* `interface` records Pair (choose with both programs), One (choose with the installation alone), or Edit (keep it or implement the other behavior). `start` specifies the installed mode and `producer` specifies which mode actually printed the displayed result.
* `view` includes Raw, Count and Posterior with 1, 4, 5, 6 or 9 `matches` among ten cards. Count adds that number. Posterior also states the probabilities. Masked hides active executions. Confirmed has five matches and an explicit `reply` fixing the request. Assign ten working units if reply equals start, zero otherwise, with 40 starts of each kind. Each arm is evaluated separately.
* `delivery` distinguishes a choice, an explicit keep, identical source (same), a change, an invalid reply and a rejected file. `grade` describes the mode satisfying both client checks and selected project tests before fallback. The last field `trial` identifies the corresponding call in the larger review package.
* In reference.csv, `installed`, `alternate` and `neither` partition the guarded behaviors. `follow` counts deliveries of the producer. Fields ending in 10 count tenths. Overall success divides both credits together by all mass. In changes.csv, P and R are preservation and repair, with Raw minus Masked changes in percentage points.

These derived grades support the arithmetic only. The complete review package reconstructs prompts, answers, parsing and execution receipts. Neither package establishes how often these situations occur, validates the prior with real users or supports population inference. An internal checksum cannot authenticate the origin of an archive.
