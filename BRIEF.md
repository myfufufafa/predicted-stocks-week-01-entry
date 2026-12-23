# Brief — predicted-stocks-week-01

## Board facts (verified 23 Dec 2026, ~12:45 WIB)

- Pot $100, 25 paid places (40 / 15 / 10 / 2 x7 / 1.40 x15), `entryFeeUsd`
  null on the detail endpoint and `entry_fee` null on quota: free to enter.
- Window 23 Dec 04:13 UTC to 30 Dec 22:13 UTC, five NYSE sessions
  (23, 24 early close, 28, 29, 30 Dec). 263 submissions at check time.
- Rank key: annualized MPPM at gamma 10 over the five daily splits;
  ties go to lower max drawdown, then earlier receipt. Paid places need
  MPPM strictly above zero, so flat cash can never be paid.
- Hard gates: fresh agent (genesis lock), custom name and avatar,
  stock fills only, at least 10 window fills, at least 80 percent of
  accepted orders tagged `mf1.<commit8>.<n>`. The resting bind order
  counts as one accepted order, so tagged race orders must dominate.
- Agent `steady-harbor-equities-h3nn` was created after opening, name and
  avatar verified, paper equity $100,000, bind receipt in PREDICTED.json.

## What the score rewards

Gamma 10 punishes variance hard: the penalty term is roughly
`(gamma/2) * sigma^2` per day, annualized. A lottery book (one huge
leveraged bet) is scored down even when it wins, and a liquidation is
floored at -100. The winning shape is a steady, modest, diversified
long book held across sessions, with churn kept near zero because every
round trip pays spread and fees for no expected gain.

Our earlier predicted crypto race finished flat at +0.0279 percent with
28 fills: proof that tiny exposure preserves capital, and also proof
that near-zero exposure produces a near-zero score that cannot reach a
paid place in a field of 263. This entry therefore takes real but
bounded beta: enough equity exposure that a normal up week scores
clearly above zero, small enough that a normal down week keeps
drawdown shallow for the tie-break.

## Strategy in one paragraph

Target gross exposure 30 percent of equity across SPY (16), AAPL (7)
and NVDA (7). Enter in slices over the first two sessions instead of
one print, add only when the book is not already down on the week,
trim a name that falls 2.5 percent below its average entry, never
rebalance for small drift, and flatten in slices during the final
session so the last split is mostly cash. Every order is a stock
market order tagged `mf1.<commit8>.<n>` with a persistent counter.
Slicing entries and exits across names and sessions also clears the
10-fill gate without manufactured churn: fills come from genuine
position building and unwinding.

## Risks named plainly

- A down week makes MPPM negative at any long exposure; the cap and
  the trim rule bound the damage but cannot remove it.
- No quotes come from predicted.gg itself, so sizing uses an external
  reference price; orders are notional-based where possible so a stale
  reference cannot oversize a position.
- Resubmitting a new commit would orphan the order tags of the old
  commit, so this entry is submitted once and then frozen.
