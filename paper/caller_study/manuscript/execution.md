### When a different default changed a program result

Every one of the 336 new calls reached the target declaration. We recorded 321 returns and 15 exceptions. Twelve exceptions were ValueError in simplejson and three were TypeError in Click. The value and type at the declaration matched the planned setting in all 462 recorded entries, including repeated entries within a call. Omission produced the same measured result as explicit use of the installed value in 112 of 112 comparisons. Editing the default left all 112 explicit comparisons unchanged.

Each of the 28 new package inputs contributed two migration directions. Changing the destination file altered the measured result in 30 of these 56 cases. For example, for the two bytes with hexadecimal values 00 and ff, the MessagePack packer produced a200ff with use_bin_type set to False and c40200ff with it set to True. The two settings produced the same encoding of the list [0, −1, 65536]. In Click 7.0, setting the prefix to None led to a TypeError for the narrow help display in the rename example. In Click 8.3.1 both prefix settings produced the same usage text on that input.

The informed rule reduced expected mismatch from 26.8% to 15.4% on the new inputs (Table 2). These percentages represent 600 and 344 mismatches over 2,240 equally weighted combinations of input, direction, client request, reliability and card. The reversed rule gave 856 mismatches (38.2%). All three totals reuse the same 336 measured calls. The directional prediction for the informed rule was met.

**Table 2. Expected output mismatch by package, input panel and decision rule.**

{{policy}}

All entries are percentages. Each row averages the two migration directions and four inputs per direction. The overall row weights the seven packages equally. The fixed rule minimizes calibration loss with equal prior weights. The informed and reversed rules use the stated and opposite reliability, respectively. The earlier and new panels share calibration data.

The improvement came from 16 input-direction combinations in three packages. The other 40 showed no difference between the two rules. The reduction was 30 percentage points for Falcon and msgpack and 20 for simplejson (Fig 3).

**Fig 3. Reduction in expected mismatch when the rule uses the example's stated reliability.** Each mark gives the fixed rule's mismatch percentage minus the informed rule's percentage for one input panel. The comparison uses the first calibration example with different outputs where one exists. Positive values indicate fewer mismatches. Each package contributes eight input-direction combinations per panel.

Leaving one package out at a time gave reductions from 8.3 to 13.3 percentage points. Excluding the six input-direction combinations with an exception in the comparison left 50. The fixed rule then gave 25.0% mismatch and the informed rule gave 15.4%, a reduction of 9.6 points. The earlier panel yielded reductions of 10.0 points overall and 7.7 points among its 52 comparisons without exceptions.

The choice of calibration example mattered. In an exploratory sensitivity analysis, giving both examples equal weight produced 18.9% mismatch on the new inputs. Always taking the first gave 15.4%, while always taking the second gave 22.5%. All three comparisons used the same fixed baseline of 26.8%.

### How many errors can a different setting prevent?

The destination output changed on 30 new input-direction combinations, yet a reliable example helped on only 16. On those 16, the two settings gave distinct results and each result was preserved across releases. A fixed choice made 20 errors in the 40 cases per input and direction. Using the reliability reduced this to four. On the other 14, the reference produced the same result for either request. One destination file always reproduced it, so information about the request had no value.

In another 14 combinations the reference produced two distinct results, but the destination could produce only one of them. Even a selector told exactly what the client requested had to miss half the time. In the remaining 12 combinations all four results agreed. Together these cases explain the lower bound of 280 mismatches in 2,240 comparisons (12.5%) with the true request known. The best possible loss given the displayed example and its reliability was 344 mismatches. The calibrated rule reached that bound on this panel. Of its 344 mismatches, 280 therefore persisted even with perfect information about the request.

### Changing where the inputs came from

Across the two serialization libraries we found 59 eligible expressions. The 56 msgpack occurrences yielded 23 distinct values, and the three simplejson occurrences yielded two. All 300 calls returned normally. Omission matched the explicit setting in all 100 comparisons and the edit left all 100 explicit results unchanged. Only four msgpack values gave different results under the two settings in either direction. All four contained bytes. Neither simplejson value distinguished the settings.

With equal weights for packages and then for distinct inputs within each package, expected mismatch was 4.35% for the fixed rule, 0.87% for the informed rule and 7.83% for the reversed rule. Weighting inputs by occurrence within package gave 4.91%, 0.98% and 8.84%, respectively. On the constructed inputs for these same two packages, the three rates were 31.25%, 6.25% and 56.25%. Thus the estimated benefit of the informed rule fell from 25.00 to 3.48 percentage points when we changed the inputs. The two simplejson literals excluded the nonfinite numbers that exposed the setting in our constructed examples.
