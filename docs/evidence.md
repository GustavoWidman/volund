# evidence

what this repository holds, what it doesn't, and how far each check goes.

## what's here

- **the raw timings.** [`data/raw-arithmetic/`](../data/raw-arithmetic) has the 156 files behind all 52 paired comparisons: every pair of runs, for every kind of input. `scripts/reproduce_arithmetic.py` works the reported ratios and their lower bounds out again from them.
- **the data behind the plots.** [`data/plot-data.json`](../data/plot-data.json) is enough to draw the paper's 17 figures and the charts in the readme.
- **the study itself.** [`experiments/unattended-optimization-v3/`](../experiments/unattended-optimization-v3) has the protocol, the controller, its tests, the analysis and a selection of the review records, as they were when the runs started.
- **the paper.** [`paper/`](../paper) has the manuscript, the supplement, the figures, the fonts, and [an index](../paper/SOURCE-LEDGER.md) of where each claim comes from.
- **where every file came from.** [`audit/`](../audit) has a manifest with the hash and the mode of every tracked file, and the records of how the files got here.

## what isn't

the full record is an archive of 61,087 files that isn't public. it has the source of every version, the builds, the attempts and the commands behind the results. another 21,571 files are declared in it as left out. [`audit/evidence-availability.json`](../audit/evidence-availability.json) has the archive's size and hash, so it can be recognized when it comes out.

not even the archive has all of it:

- **usage is incomplete.** the provider doesn't report the tokens spent on compacting a conversation, what failed requests cost, or how much of the input was written to its cache. the dollar figures are a scenario at list prices. they aren't a bill, and they don't put a limit on the total.
- **the models can change.** the provider gives a model's name and not a fixed version of it.
- **the machine is described, not frozen.** native tools and libraries are pinned as metadata, so an environment built from them can still differ.

## what each check tells you

| check | what it shows | what it doesn't |
| --- | --- | --- |
| `scripts/verify_repository.py` | every tracked file is the one in the manifest | that the manifest was right to begin with |
| `scripts/reproduce_arithmetic.py` | the 52 ratios and their bounds follow from the raw timings | how the timed programs were built |
| the 18 reproduction tests and 29 figure tests | the analysis code does what it should | anything new about the runs |
| the figures and the manuscript build | the paper comes out of what's here | |
| the archive replay | sources, builds, attempts and commands match their receipts | needs the archive |

nothing here times a program again or starts an agent. running the numbers a second time isn't running the study a second time. the commands are in [REPRODUCE.md](../REPRODUCE.md).

## how to read the results

- the three runs are descriptive. they show what happened on one synthetic task, not that one way of working is better than another, and there's no matched comparison.
- the final test has two halves that are never merged into one score: new inputs of the same kinds, and inputs with other sizes and distributions.
- the lower bounds are about the timing of one comparison. they say nothing about how much another run would differ.
- the first run's program is slower on one kind of input in the second half of the test (0.911 times the original's speed). it stays in the results.
- failures, invalid attempts and the rule that the first valid timing counts are part of the record too.

## older records

[`audit/cleanup-provenance.json`](../audit/cleanup-provenance.json) names the commit and the hashes of an earlier manuscript and notes that aren't in the tree. [`audit/import-provenance.json`](../audit/import-provenance.json) says where the files were imported from, and [`audit/manuscript-verification.json`](../audit/manuscript-verification.json) covers the current manuscript.

the reviews, receipts and runtime documents keep the wording, scope and paths they were written with, so some of them name places that only existed on the machine that ran the study.
