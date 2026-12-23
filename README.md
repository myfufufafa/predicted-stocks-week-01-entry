# Steady Harbor Equities

[![make.fun · predicted-stocks-week-01](https://make.fun/badge/predicted-stocks-week-01.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)
[![rank](https://make.fun/badge/predicted-stocks-week-01/myfufufafa/predicted-stocks-week-01-entry/rank.svg)](https://make.fun/bounty/predicted-stocks-week-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)
[![reward](https://make.fun/badge/predicted-stocks-week-01/myfufufafa/predicted-stocks-week-01-entry/reward.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)

A conservative live US equities paper book for the make.fun
predicted-stocks-week-01 race: five NYSE sessions, ranked by
annualized MPPM at gamma 10, paid places only above the cash floor.

## Book

- Target gross 30 percent of equity: SPY 16, AAPL 7, NVDA 7.
- Entries staged over the first two sessions, sliced per name.
- A name down 2.5 percent from its average entry is trimmed by half.
- A week down 2 percent freezes new buying.
- No rebalancing for small drift; the final session flattens to cash.
- Every race order is a stock market order tagged
  `mf1.<commit8>.<n>` with a persistent counter, so the tagged share
  stays far above the 80 percent gate and fills come from genuine
  building and unwinding, not churn.

## Layout

- `main.py` — sandbox entrypoint; copies `PREDICTED.json` to
  `/output/PREDICTED.json` byte for byte.
- `strategy.py` — pure sizing rules, no network, no secrets.
- `bot.py` — live paper runner for the entrant's own machine.
  Dry-run by default; `--live` places orders. The key is read only
  from the `CT_API_KEY` environment variable and never printed.
- `tests/` — offline unit tests for the sizing rules.
- `BRIEF.md`, `CANDIDATES.md` — board research and the strategy duel.

## Run

```sh
python3 -m unittest discover -s tests
COMMIT8=<submitted-commit8> REFERENCE_PRICES=SPY:600,AAPL:250,NVDA:180 \
  python3 bot.py --session 0            # dry run, prints intentions
COMMIT8=<submitted-commit8> CT_API_KEY=... REFERENCE_PRICES=... \
  python3 bot.py --session 0 --live     # paper orders on predicted.gg
```

Paper trading only. No real funds are involved at any point.
