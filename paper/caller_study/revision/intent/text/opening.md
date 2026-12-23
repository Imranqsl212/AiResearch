# What a passing test can miss when language models choose Python defaults

**Short title.** Language models and Python defaults

**Author information.** Author review copy. The byline, affiliations and correspondence details await confirmation.

## Abstract

{{abstract}}

**Keywords.** software testing, language models, default arguments, probabilistic inference, regression testing, Python

## Introduction

A service receives integers and byte strings. Its regression test serializes a list of integers and checks the resulting bytes. Two versions of its Python client pass. Yet the same two clients disagree on a byte string. With one default, the receiver recovers the original bytes. With the other, the receiver tries to decode them as text and raises an exception. The difference turns on one argument of the MessagePack packer [@msgpack]. How could an assistant choose between these clients, and what would a passing test tell us about that choice?

A recorded call answers a question about what ran. A change request asks what should run next. A maintainer may have supplied the call to illustrate a behavior worth preserving or to reproduce a fault. This distinction is one aspect of the test oracle problem [@oracle]. Studies of default changes in scikit-learn, NumPy and pandas have traced which client calls rely on the old settings [@defaults,scikit]. Running client tests across dependency updates can identify behavioral changes that affect those clients [@breaking]. Benchmarks for library evolution measure whether generated code works with a target version [@libeval,chameleon]. Testora compares behavioral differences with intentions expressed in pull requests [@testora]. Work on dependency repair also uses executions to locate breaks that leave the public interface intact [@repair].

In Ambig-SWE, an agent can ask a user to clarify an incomplete issue before implementing a solution [@ambigswe]. Here we fix the available evidence and give the model two ready-made files. We can then ask how much a decision costs when the model must choose without further dialogue. Table S7.1c relates these choices to earlier evaluation methods.

A small test suite may accept a patch that fails on additional inputs. This problem is documented in automated repair and code generation [@overfit,evalplus]. We ask whether the format of a decision can determine which side of such a discrepancy a caller sees. For a fixed request, exchanging the menu entries should preserve the physical file chosen. Reversing the meaning of an informative example should change it. A model can succeed at one of those tasks while failing the other.

Behavioral tests, contrast sets and families of related code questions motivate measuring success across related prompts [@checklist,contrast,neighbours]. Prior work separates sensitivity to option order from preferences for answer tokens [@label,row,wei]. In experiments with GPT-4 and Llama 3.1, warning the models about randomized labels and order did not remove these biases [@brucks]. In software maintenance the ambiguity can be greater. A prompt may move both the menu of edits and a second list giving their probabilities. We can keep one list in place while moving the other, and test whether the selected program still behaves the same. A further difficulty is that a probability statement can do part of the inference for the model [@qiu,prob]. We therefore distinguish revealing how the example was chosen from supplying the probabilities of the requests themselves. We keep the response parser fixed across those conditions [@score,format].

An earlier study of Python releases suggested that a model could follow an explicit instruction yet repeat a choice when the evidence reversed [@prior]. We reanalyzed those decisions and related experiments to ask whether gains on individual prompts survived other presentations of the same problem. We then registered a single comparison on a new panel of 30 libraries [@osf]. Does revealing the reliability of a recorded example reduce expected disagreement with a requested implementation on inputs withheld from the model? The registration covers that comparison. The earlier analyses and a separate study of public test files provide context.
