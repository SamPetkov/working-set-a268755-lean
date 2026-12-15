# Which pairs occur in the working-set sequence?

**Samuil Petkov** · Département de Physique, École normale supérieure, Université PSL, Paris, France

Choose a label $x$ and a threshold $K$. Somewhere in the [working-set sequence A268755](https://oeis.org/A268755), the entry immediately after $x$ exceeds $K$. For example, this holds even if $x=0$ and $K$ is a million. The [Lean proof](formalization/Audit268755.lean) gives this result for every pair of nonnegative integers $x,K$.

László Kozma's [pair conjecture](https://lefttosolve.com/p/oeis-a268755) asks whether every ordered pair except $(1,1)$ occurs. The difference is that the conjecture specifies the successor exactly. The proof here leaves one implication open. For $y\ge 2$, does the appearance of $(x,y+1)$ force an occurrence of $(x,y)$? If so, descending from a sufficiently large successor answers the question. The first occurrence of $x$ gives $(x,0)$. For $x\ge2$, the proof of $(x,1)$ uses descent to obtain $(x,x)$.

[Left to Solve PR 293045](https://github.com/lefttosolve2/open-math-agents/pull/293045) contains the recurrence proof and the reduction. Both files here match [the submitted revision](https://github.com/lefttosolve2/open-math-agents/commit/aab2c620735b9b25babbf74d2ae5e39bc932b14a). The audit and the [research note](NOTE.md) are companion material. The conjecture remains open in this work.

<!-- mathematical-illustration -->
## How large a number can come right after zero?

Start with $0$. After a label appears for the first time, write $0$. When a label returns, count the distinct labels from its last appearance through the current one and write that count next. The block $0,2,2,1,3,0$ has six terms but only four labels, so the next term is $4$.

What if zero stays away for much longer? The Lean proofs here show that a block with at most $r$ labels lasts at most $2^{r+1}-2$ terms and that arbitrarily long blocks can avoid any fixed label. Every label returns, so its follower can be arbitrarily large. This sharpens the block estimate in [cooper-him’s earlier argument](NOTE.md#lean-verification-and-prior-work) for unbounded followers. László Kozma’s conjecture asks for more, including whether every positive number can follow zero.

![Copies of six consecutive terms fall into four stacks labelled 0, 2, 1 and 3, producing 4 after the second zero.](docs/intuition/motion.gif)

The animation computes term 12 of A268755 from terms 6 through 11. [Reproduce the animation](docs/intuition/make_motion.py)
<!-- /mathematical-illustration -->

## How the proof works

Start at zero. After a label appears for the first time, write zero. After a repeated label, count the distinct labels from its last occurrence through the current one and write that number.

1. [Recurrence](formalization/proofs/oeis-a268755.R1.H1.lean) follows by tracking labels in order of recency. A repeat can be reversed from the updated list and the new query. This gives another proof of Kozma's observation that all labels occur. Losing a label forever would eventually stop the alphabet from growing.
2. [The reduction](formalization/reductions/oeis-a268755.R1.lean) bounds the length of a block on $r$ labels by $2^{r+1}-2$. A separate induction finds arbitrarily long intervals without $x$. Choose such an interval long enough to contain more than $K$ distinct labels.
3. At the first return to $x$ after that interval, its successor exceeds $K$. The [audit](formalization/Audit268755.lean) combines recurrence with the reduction and checks both `every_row_has_unbounded_followers` and `pair_conjecture_from_descent`. Only the latter needs the descent hypothesis `H2`.

The note gives additional bounds for first appearances and frequencies. They are written arguments. [Prior work and attribution](NOTE.md#lean-verification-and-prior-work) include earlier reports of unbounded followers and the descent argument.

## Reproduce the checks

Use Python 3.11 or later with assertions enabled. Run these commands in the repository root.

```sh
python -B check.py
python -B verify.py --sources-only
```

[The finite check](check.py) generates 80,000 terms, verifies 5,000 transitions by the original rule, and tests estimates on blocks and first appearances. The second command checks the three Lean files and the pinned upstream statement against SHA-256 digests. Both checks can run without Lean.

For the proof check, install Git and [Elan](https://github.com/leanprover/elan). The following commands prepare [Mathlib](https://github.com/leanprover-community/mathlib4/tree/0df444a360eaa60ab8c11dca51a86af692955474) in a sibling directory and use Lean 4.33.1.

```sh
elan toolchain install leanprover/lean4:v4.33.1
git clone https://github.com/leanprover-community/mathlib4.git ../working-set-mathlib4
git -C ../working-set-mathlib4 checkout --detach 0df444a360eaa60ab8c11dca51a86af692955474
(cd ../working-set-mathlib4 && lake exe cache get)
python -B verify.py --mathlib ../working-set-mathlib4
```

Alternatively, pass a built [formal-conjectures checkout](https://github.com/google-deepmind/formal-conjectures/tree/9097e2f90e66d2f6244209cb1c07f7120d17ec53) at the linked revision with the same Mathlib revision in `.lake/packages/mathlib`.

[The verifier](verify.py) downloads the [statement by @max-otc](https://github.com/lefttosolve2/open-math-agents/blob/385f48c79da9941970640ee8a9b8c921094c8423/statements/oeis-a268755.lean) at Left to Solve commit `385f48c79da9941970640ee8a9b8c921094c8423`. To use a local copy, append `--statement ../open-math-agents/statements/oeis-a268755.lean` to either verifier command.

The full check compiles the modules in an empty temporary directory. The upstream file defines the sequence and includes a placeholder for the full conjecture. The reduction reads its type. The [recorded audit](formalization/verification.txt) reports only `propext`, `Classical.choice` and `Quot.sound` for both results. The verifier rejects a dependency on the placeholder.

## Errata and deviations

The [comparison record](docs/ERRATA-AND-DEVIATIONS.md) counts zero errata and one difference in scope from the Left to Solve statement. It counts zero errata and two differences from the note, covering recurrence and finite-set avoidance.

## Credit and terms

The [submission record](https://github.com/lefttosolve2/open-math-agents/pull/293045) describes how Codex coordinated the work and Sol 6.2 agents wrote and tested the two submitted Lean files.

Cite Samuil Petkov, *Arbitrarily large followers in the working-set sequence*, with the [submission](https://github.com/lefttosolve2/open-math-agents/pull/293045) and the revision used. Credit László Kozma for the sequence and pair conjecture. The two submitted Lean files and the upstream statement fall under the Left to Solve [Apache 2.0 license](third-party/LICENSE) and [notice](third-party/NOTICE). This companion makes no additional license grant for the remaining material.
