# Candidate strategies — duel record

Five structurally different books were considered before building.
Elimination order: hard gates first (fills, tags, stock purity),
then MPPM gamma-10 shape, then operational risk.

1. **Flat cash after 10 tiny round trips.** Passes fills and tags,
   fails the point of the board: MPPM stays at or below zero after
   fees, and paid places require MPPM above zero. Eliminated first.
2. **Single-name momentum, 80 percent NVDA.** Highest upside, worst
   variance penalty at gamma 10 and worst drawdown tie-break. One
   bad session ends the week. Eliminated on score shape.
3. **Intraday mean-reversion scalping on SPY.** Needs quotes the
   venue does not serve, pays spread dozens of times, and each
   extra order is another chance to break the tagged share.
   Eliminated on churn and data risk.
4. **Equal-weight basket, 60 percent gross, daily rebalance.**
   Diversified, but daily rebalancing churns and 60 percent gross
   doubles the variance penalty versus the chosen book for the same
   expected drift sign. Eliminated in the final duel.
5. **Staged diversified beta, 30 percent gross cap (chosen).**
   SPY-heavy with two large-cap satellites, sliced entries over two
   sessions, a per-name trim rule, no small-drift rebalancing, and
   a sliced flatten in the final session. Beats candidate 4 on
   variance penalty and fees, beats candidate 1 by actually being
   able to score above zero, and clears the fill gate from genuine
   building and unwinding rather than manufactured trades.

Duel summary: 5 over 1 (can be paid), 5 over 2 (score shape),
5 over 3 (no quote dependency, no churn), 5 over 4 (half the
variance penalty, fewer orders). Candidate 5 is the entry.
