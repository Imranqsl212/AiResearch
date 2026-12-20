# Choosing Python defaults from noisy examples with compact language models

**Running title.** Inferring Python defaults

**Author information.** Names, affiliations and correspondence details await author approval.

## Abstract

When a Python library changes a default argument, an example can show how code ran without revealing what the caller wanted. We asked whether compact language models that follow explicit instructions change their choices when the reliability of the same observation reverses. We paired 60 Python installations with two letter assignments and compared direct orders with inferences under known sampling rules. We also measured how choosing a default affected program outputs in seven packages. After stopping a CPU study early, we specified a separate GPU experiment and collected all 15,384 planned responses. Only SmolLM2 met the joint criterion for following orders and repeating a reply when the evidence reversed. The prediction required two of three profiles. SmolLM2 followed 240 of 240 direct orders but chose A on every evidence prompt, giving 120 correct answers out of 240. Granite and Qwen2.5-Coder also chose a constant letter on evidence prompts and failed the direct controls. On new program inputs, a separate rule using the reliability of an example reduced expected mismatch from 26.8% to 15.4% relative to a fixed rule. Three packages accounted for the reduction. Even knowing the requested setting could not reduce mismatch below 12.5% with the available files. A reliable evaluation must distinguish the ability to follow an instruction, the information an example provides and the behavior the candidate edits can produce.

**Keywords.** software testing, language models, Python, default arguments, API migration, test oracles, reproducibility
