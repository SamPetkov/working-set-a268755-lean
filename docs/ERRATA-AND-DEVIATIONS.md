# Errata and deviations

This record compares [the research note](../NOTE.md) in this revision with the supplied Lean files and [the Left to Solve statement](https://github.com/lefttosolve2/open-math-agents/blob/385f48c79da9941970640ee8a9b8c921094c8423/statements/oeis-a268755.lean) at commit `385f48c79da9941970640ee8a9b8c921094c8423`. A confirmed false assertion in a source would count as an erratum. A change of scope or proof method counts as a deviation. Each row counts once. Editorial changes and outstanding conjectures contribute no errata.

| Source | Errata | Deviations |
| --- | ---: | ---: |
| Left to Solve A268755, declaration `main` | 0 | 1 |
| Research note in this repository | 0 | 2 |

## Comparison

| Source and location | Difference | How to check it |
| --- | --- | --- |
| Left to Solve, `OMA.S_oeis_a268755.main` | The target asks for every prescribed pair other than $(1,1)$. Unbounded followers alone do not prescribe a successor. The deduction of the full statement retains the hypothesis `H2` for $y\ge2$. | [Audit](../formalization/Audit268755.lean), declarations `every_row_has_unbounded_followers` and `pair_conjecture_from_descent`. |
| Note, “Recurrence of each label” | The note bounds the next occurrence by tracking the number of older labels. Lean proves recurrence by showing that an eventual omission would bound the alphabet. It does not formalize the time estimate. | [Recurrence proof](../formalization/proofs/oeis-a268755.R1.H1.lean), declaration `recurrence_of_surjective`. |
| Note, “Long intervals avoiding any finite set” | The note gives a numerical recursion for a sufficient interval length depending only on the size of the forbidden set and the window length. Lean proves the existence of a bound uniform in the starting position for each fixed set and window length. | [Reduction](../formalization/reductions/oeis-a268755.R1.lean), declarations `avoidance` and `highFollowers`. |

## Scope

All sequence positions used for pairs are positive. Lean's value at index zero does not change the convention. The two submitted Lean files are unchanged. The separate audit joins their results without adding an assumption to the recurrence proof.

The frequency and first-occurrence estimates, and the precise recursive bounds in the note, are outside the formal claims. The [finite tests](../check.py) illustrate these estimates on an initial segment.
