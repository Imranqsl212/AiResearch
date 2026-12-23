## Results

### The separate check missed some differences by design

Both execution orders completed for all 30 projects. We recorded 2,400 calls across the two candidate files and the two explicit requests. Every candidate agreed with its own explicit reference on all ten inputs and every repeat reproduced the first observation. The candidates differed on 164 of 240 withheld inputs, ranging from one to eight per project. Three calibration outputs were ambiguous, in json5, w3lib and prettytable. The remaining 27 distinguished the settings. This produced 27 × 72 + 3 × 44 = 2,076 primary prompts per profile, including 480 controls, 228 hidden, 456 stated and 912 posterior prompts.

Both files passed the fixed check and differed on at least one withheld input in 21 of 30 projects, or 42 of 60 project–request combinations. This fraction depends on the chosen checks. Across the same projects, a single input drawn uniformly from the eight withheld inputs would miss all differences 31.67% of the time. Drawing two without replacement reduced this fraction to 10.36%. These calculations describe this set of inputs only.

### Revealing how an example was chosen

{{primary}}

### When outputs mean different things to a receiver

Five document-producing clients contributed 40 withheld input pairs. The serialized outputs differed for 29. Only two pairs differed when read back using the chosen parsers. For hjson the difference disappeared when we ignored nested mapping order. For tomli-w 1.2.0 a string containing a carriage return followed by a line feed came back with the line feed alone under one setting. The other preserved both characters. The two files had passed the separate check on a short string. The writer documents this risk of multiline strings [@tomli]. Preserving the exact sequence matters to a caller that requires that behavior. A consumer that normalizes line endings can accept both.

The Olmo 3 profile changed files in five of the 16 paired presentations of this TOML task when only the two probability lines exchanged places. Consider prompts 1686 and 1689 in Fig 1. The request for file A had probability 0.9 in both. Olmo 3 chose A in the first and B in the second. The files differed on six of the eight withheld inputs. The expected fraction of exact mismatches was therefore 0.1 × 6/8 = 7.5% for A and 0.9 × 6/8 = 67.5% for B. Only the line-ending example produced different parsed values. If the caller requested A, changing to B lost the carriage return despite the passing check. If the caller requested B, the same change corrected the choice. These are measured outputs under specified requests. We did not observe either request in a production system.

The external test suite yielded 237 distinct strings. We removed the empty string, the sole overlap with our constructed inputs. The two writers produced different documents for 25 of the remaining 236 strings. Both parsers recovered all 236 strings exactly with the default set to False. With True, each recovered 233 exactly and lost a carriage return in the other three. Across the three profiles, moving the probability for False to the second line changed the choice from False to True in nine of 48 pairs and from True to False in one (Table S7.11b). Thus the same presentation change could introduce or resolve a mismatch for a caller requiring exact preservation.

{{secondary}}
