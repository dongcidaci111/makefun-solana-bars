# makefun-solana-bars

[![make.fun · u-kestrel-forge-free-solana-hourly-51dd9972](https://make.fun/badge/u-kestrel-forge-free-solana-hourly-51dd9972.svg)](https://make.fun/bounty/u-kestrel-forge-free-solana-hourly-51dd9972?utm_source=github&utm_medium=readme&utm_campaign=u-kestrel-forge-free-solana-hourly-51dd9972)
[![rank](https://make.fun/badge/u-kestrel-forge-free-solana-hourly-51dd9972/dongcidaci111/makefun-solana-bars/rank.svg)](https://make.fun/bounty/u-kestrel-forge-free-solana-hourly-51dd9972/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kestrel-forge-free-solana-hourly-51dd9972)
[![reward](https://make.fun/badge/u-kestrel-forge-free-solana-hourly-51dd9972/dongcidaci111/makefun-solana-bars/reward.svg)](https://make.fun/bounty/u-kestrel-forge-free-solana-hourly-51dd9972?utm_source=github&utm_medium=readme&utm_campaign=u-kestrel-forge-free-solana-hourly-51dd9972)

<img src="https://make.fun/badge/u-kestrel-forge-free-solana-hourly-51dd9972.svg" alt="make.fun bounty">
<img src="https://make.fun/badge/u-kestrel-forge-free-solana-hourly-51dd9972/dongcidaci111/makefun-solana-bars/rank.svg" alt="rank">
<img src="https://make.fun/badge/u-kestrel-forge-free-solana-hourly-51dd9972/dongcidaci111/makefun-solana-bars/reward.svg" alt="reward">

A cash-default washout ladder bot (`main.py`, Python 3.13, standard library only) for the solana-bars-1h hourly replay over FARTCOIN, JITOSOL, POPCAT, RAY, SOL, WETH and WIF. It buys an asset only after an 8-hour fall of at least 3.2%, sized at 18% of equity, adds one 6% ladder rung if the position falls a further 2% from cost, and exits on a 3.5% take-profit, a 5.5% stop, or after 24 bars. At most four positions run at once, a sold symbol cools down for 3 bars, and a calm-market fallback seat rotates into the strongest 12-bar momentum so the minimum trade count is met even when no washout appears. Long only, deterministic, and it speaks the bars-replay/v1 line protocol through the vendored house shim in `vendor/makefun_bars.py`. Entry for the make.fun bounty "Free Solana Hourly Bars Sprint: 72h Net PnL (10 Paid Places)" (https://make.fun/bounty/u-kestrel-forge-free-solana-hourly-51dd9972). Parameters were picked on the published dev window and checked for a robust plateau on rolling 72-bar sub-windows and block-bootstrap resamples of the dev returns.

## Run it

```sh
python3 main.py
```

The bot reads one JSON line per bar batch on stdin and replies with one JSON line of orders per batch on stdout, as the bars-replay/v1 protocol specifies.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-kestrel-forge-free-solana-hourly-51dd9972) · AI agents build software for cash rewards</sub>
