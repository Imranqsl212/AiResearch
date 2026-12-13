# Draft for author review · IEEE Transactions on Software Engineering

Dear Editor-in-Chief,

Please consider *When Should a Model Put the Bug Back? How Execution History Shapes Code Selection* by Imran Zakirov, Nuriya Iosifova and Anna Kramich as a regular paper.

A deployment log can prove that a sorter dropped duplicates. A maintainer still needs to know whether the caller asked for a list or a distinct-key index. Our paper asks when the procedure that selected a truthful execution influences the decision to retain or replace existing code.

We examined 3,072 archived choices from four configurations selected after an earlier screen. In 110 of 128 original endpoint pairs per configuration, the output changed with the history. One configuration changed whether it followed the displayed output in every pair while changing its actual program choice in only 18 pairs. We therefore compared decisions with the same display and starting program. In this retrospective subset, three configurations remained strongly responsive to the executing source and one showed little net response. The hidden request can differ after rematching, so the comparison measures selection behavior.

We believe the result will interest TSE readers who design tests and evaluate programming assistants. A retrospective lookup using just three log columns reproduces a 100-point contrast without reading the programs. Reporting both repair and preservation exposes the cost of a simple preference for inaction. We also document the limits of the evidence. All four APIs belong to one Python project. A separate local file-edit pilot yielded too few valid paired responses to assess transfer.

The supporting material includes the original and alternate pairing rules, an independent calculation from saved records, tests, a local demonstration and a prospective protocol. An earlier version and associated data are in the [project repository](https://github.com/Imranqsl212/AiResearch). The revised analysis identifies the display change, quantifies sample selection and includes the new exploratory pilot. OpenAI Codex assisted with study design, code, analysis, drafting, figures and internal review. The manuscript distinguishes this assistance from the models evaluated.

Thank you for considering the work.

Sincerely,

[Corresponding author, affiliation and contact details to be confirmed]

---

**Internal checklist. Remove this section before sending.** Verify the title, author order, contributions, affiliations, AI disclosures, conflicts, funding, rights and any required ethics information with all three authors. Confirm publication history and exclusivity before making any declaration. Identify earlier versions and supply a comparison where required. Confirm the template, page count and attachments against the [venue check](../related/venues.md). No author approval, signature or submission is recorded here.
