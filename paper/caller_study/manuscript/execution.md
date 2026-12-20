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
