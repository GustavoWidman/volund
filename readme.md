<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/anvil-dark.webp">
  <img src="docs/img/anvil-light.webp" width="480" alt="a hammer coming down on a glowing bar of steel on an anvil, drawn in characters, with sparks flying off it">
</picture>

# volund

what coding agents do to a program when nobody is watching.

[![paper](https://img.shields.io/badge/paper-ssrn-c9540f)](https://doi.org/10.2139/ssrn.7610439)
[![code: mit](https://img.shields.io/badge/code-mit-5d6675)](LICENSE)
[![everything else: cc by 4.0](https://img.shields.io/badge/everything_else-cc_by_4.0-5d6675)](LICENSE-CC-BY-4.0)

</div>

i gave a team of coding agents a working c++ program, asked for a faster one, and left them to it. no hints, no deadline, no budget. they had to say themselves when they were done.

i did that three times from the same starting point. each run took between 74 and 87 minutes, and each one ended with a faster program that still gives the right answers:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/runs-dark.svg">
  <img src="docs/img/runs-light.svg" alt="three step charts of how many times faster than the original program each accepted version was, by the minute it was accepted. first run: 1.71 after 28 minutes, 2.29 after 74 minutes, and 2.240 in the final test. second run: 1.28 after 23 minutes, 2.15 after 46 minutes, 4.55 after 70 minutes, and 4.547 in the final test. third run: 1.28 after 18 minutes, 2.23 after 40 minutes, 5.60 after 78 minutes, and 5.445 in the final test.">
</picture>

the interesting part is how they got there, so this repository keeps the ideas that failed next to the ones that worked. it became [a paper](https://doi.org/10.2139/ssrn.7610439) with laíza ribeiro da silva, and there's [a blog post](https://blog.guswid.com/autonomous-loops) if you'd rather read that.

it's named after völund, the smith a king kept on an island to forge for him. the work was excellent. it didn't end well for the king.

## the program

it gets a pile of events, up to a million of them, each with a time, a stream and a number. then it gets up to 4,096 questions, and each one asks about a stretch of time, on one stream or on all of them: how many events were there, what do they add up to, and what were the smallest and the largest.

[the original](experiments/unattended-optimization-v3/task/seed/engine.cpp) is 60 lines of c++. it sorts everything by time, finds the two ends of the stretch with a binary search and walks through what's in between. it's correct and nobody ever tuned it. sorting counts as part of the time, and nothing may be remembered from one call to the next.

## how a run goes

```mermaid
flowchart LR
  l["<b>lead</b><br>picks what to<br>look into"] --> w["<b>workers</b><br>profile, write<br>and test it"]
  w -- "a new version" --> r["<b>reviewer</b><br>builds, tests and<br>times it again"]
  r -- "no" --> l
  r -- "yes" --> v(["the version<br>to beat"])
  v --> l
```

- **the lead** plans and hands out work. it writes every idea down before testing it, together with the result that would prove it wrong.
- **the workers** measure, write code and run it. they run on a cheaper model than the other two: gpt-6 luna, where the lead and the reviewer are gpt-6.1 sol.
- **the reviewer** starts from a clean conversation and trusts nobody. it rebuilds the program, reruns the tests, looks for memory errors and takes its own timings. if it writes a fix itself, somebody else has to approve it.

a new version is accepted when every answer is right, it's at least 3% faster overall than the one it replaces, and no kind of input gets more than 10% slower. the first complete timing is the one that counts, so nobody gets to run it again for a nicer number.

the run is over when the lead has nothing left to try and the reviewer agrees. only then does the final test happen, on inputs none of them ever saw, and its result can't change anything anymore.

## what came out

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/inputs-dark.svg">
  <img src="docs/img/inputs-light.svg" alt="table of how many times faster the three final programs are on each kind of input, for runs one, two and three. new inputs: one stream and all, mixed 4.37, 9.89, 14.61. a few very busy streams 3.30, 6.82, 8.10. a great many streams 2.94, 7.16, 7.35. long stretches of time 1.52, 3.95, 5.66. short stretches of time 1.07, 2.48, 2.83. small batches 1.84, 1.87, 1.87. other sizes too: one stream and all, mixed 5.27, 11.91, 13.79. a few very busy streams 3.74, 12.18, 9.36. a great many streams 2.58, 6.50, 6.00. long stretches of time 1.67, 4.33, 6.31. short stretches of time 0.91, 2.67, 3.53. small batches 1.61, 1.78, 1.28.">
</picture>

- **same start, three different programs.** all of them learned to skip work nobody asked for, and to keep small summaries so that long stretches don't have to be walked one event at a time. in the second and third runs the biggest jump came with the last version, the one that brought its own radix sort. the first run's program doesn't have one.
- **an average can hide a loss.** the first run's program is 2.2 times faster overall, and about 10% slower than the original on short stretches of time once the sizes change. that's the blue square.
- **being wrong was part of it.** they wrote down 13 ideas. nine held up, three turned out wrong and one was never settled.
- **the tests earned their keep.** one version in the first run looked promising and crashed in eleven of them, because it kept a number in 32 bits that needed 64. the fixed one went in as a new version, and the broken one is still on the record.
- **most of the tokens were rereading.** the three runs went through 129 million, and 96% of them were context the provider already had cached. at list prices, what got reported comes to 17 or 18 dollars. some of the usage was never reported, so the real number is higher.

## what it doesn't show

- **it's one small made-up program**, and an easy target, since nobody had tuned it before. it says nothing about yours.
- **there's nothing to compare it with.** no person and no single agent got the same job, so i can't tell you that a team of agents is better than either.
- **three runs are three runs.** they went from 2.2 to 5.4 times faster under the same rules, which is a good reason not to trust any single one.
- **the machine was shared.** every timing alternates between the two programs to even that out, but it wasn't a quiet lab.

## check it yourself

you need python 3.12 and nothing else. none of this calls a model.

```sh
git clone https://github.com/GustavoWidman/volund && cd volund

# every file is the one that was recorded
python3 -B scripts/verify_repository.py

# work out all 52 comparisons again from the raw timings
python3 -B scripts/reproduce_arithmetic.py
```

[REPRODUCE.md](REPRODUCE.md) has the test suites, the paper's 17 figures and the manuscript itself.

this checkout has the raw timings behind every speed on this page, but not the full logs of the agents. those are 61,087 files in an archive that isn't public yet. [docs/evidence.md](docs/evidence.md) says what's here, what isn't, and how far each check goes.

## file structure

```text
.
├── paper/                 # the manuscript, the supplement and where each claim comes from
├── data/                  # raw timings of all 52 comparisons, and the data behind the plots
├── scripts/               # the two checks above
├── experiments/
│   └── unattended-optimization-v3/
│       ├── protocol/      # the rules, written before the runs
│       ├── task/          # the original program and its interface
│       ├── owner/         # what runs the agents and gives them their roles
│       ├── evaluation/    # the final test
│       └── analysis/      # figures, audits and reproduction
├── audit/                 # a hash of every file, and where each one came from
└── docs/
    ├── evidence.md        # what's in this repository and what isn't
    └── charts.py          # draws the charts on this page
```

## the paper

gustavo wagon widman and laíza ribeiro da silva (2026). *volund: an empirical study of unattended multiagent program optimization.* ssrn. [doi.org/10.2139/ssrn.7610439](https://doi.org/10.2139/ssrn.7610439)

```bibtex
@misc{widman2026volund,
  author = {Widman, Gustavo Wagon and Silva, Laiza Ribeiro},
  title  = {Volund: An Empirical Study of Unattended Multiagent Program Optimization},
  year   = {2026},
  howpublished = {SSRN},
  doi    = {10.2139/ssrn.7610439}
}
```

both pdfs are here too: [the paper](paper/volund.pdf) and [its supplement](paper/supplement.pdf).

## license

the code is [mit](LICENSE): `scripts/`, `docs/charts.py` and the programs in `experiments/`. everything else is [cc by 4.0](LICENSE-CC-BY-4.0), like the paper on ssrn. the fonts in `paper/fonts/` keep the [gust font license](paper/fonts/GUST-FONT-LICENSE.txt).

---

nobody told them when to stop. all three times, they stopped by themselves.
