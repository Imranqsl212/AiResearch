# Three minutes at the lectern

## 0:00–0:15 When Should a Model Put the Bug Back?

Imagine you’ve just fixed a sorter that dropped duplicates. A teammate sends you a build log showing the old behavior. Should your coding assistant undo the fix?

## 0:15–0:50 Should the sorter keep both copies of 8?

A list needs both eights. An index needs one. The log proves B ran. Which version did the caller want?

Picture ten equally likely cards. Each tells the runner to honor the request or do the opposite. With equal odds and equal costs, four matches favor A. Swap the letters in columns seven and nine. Six matches favor B, with exactly the same output.

## 0:50–1:25 Three V2 settings tracked the active runner

In the original V2 comparison, the output changed in 110 of 128 pairs per setting. So we matched on output and starting code.

As matches rose from one to nine, we counted choices of the program that ran. Subtract the change for the unrelated runner. Three settings moved about a hundred percentage points. One barely moved overall. The hidden request could change, so we can’t infer better results for one caller.

## 1:25–1:51 Three columns can produce a 100-point shift

Do you need the whole log to get that result? Suppose you know which program ran. Check any three columns. With one match in ten, most must disagree. With nine, most must agree.

Every triple reproduces the large shift. We still don’t know how the models decided.

## 1:51–2:29 All three profiles scored near 480 out of 960

Now try four and six matches with three different local models. The safer choice is to go against the output at four and follow it at six.

A constant choice within each context agrees half the time. A rule that checks just four positions per decision can reach 640 agreements. The models saw the full log and scored at or just above half. Even perfect decisions meet the hidden request only sixty percent of the time on average.

## 2:29–3:00 Confirm the requirement, then test the change

In a separate control, a tool changed a default and caused infinite recursion. Passing the old argument explicitly fixed that case. Eight changes still left the documentation wrong. The tool could suggest edits for about nine percent of the other functions we checked.

For our sorter, ask the caller whether duplicates belong. Turn the answer into a test.
