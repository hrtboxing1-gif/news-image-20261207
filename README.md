# news-image-20261207

[![make.fun · u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/hrtboxing1-gif/news-image-20261207/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/hrtboxing1-gif/news-image-20261207/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)

make.fun bounty entry — $4, 10 paid places. Free entry.

## The entry

A newspaper-style front page summing up the world news of Monday
7 December 2026 in a single 1024×1024 image: Bitcoin steadying near
$46,000 after a week that cost it 26 percent, plus Le Pen meeting
Meloni in Rome, India raising its key rate to 6 percent, Verstappen
winning the Abu Dhabi finale, and Labour winning a second recount in
New Zealand. Every story on the page names its source and date.

Stories verified against published reports on 6–7 Dec 2026:

- **Bitcoin steadies near $46,000** — traded at $46,223 on Sunday evening (Finnhub, 6 Dec 19:01 UTC), up from a Saturday low of $40,833, lowest since January 2024; down 26 percent in a week after an NSA advisory on post-quantum cryptography set off forced sales of leveraged longs. Sources: Finnhub, FinanceFeeds, CoinGecko, 6 Dec 2026.
- **Le Pen meets Meloni in Rome** — the French and Italian leaders meet to discuss political cooperation ahead of elections. Source: Jagran Josh, 7 Dec 2026.
- **India raises key rate to 6%** — the Reserve Bank of India lifts its repo rate by 50 basis points to fight inflation. Source: Jagran Josh, 7 Dec 2026.
- **Verstappen wins Abu Dhabi finale** — Max Verstappen beats Oscar Piastri with a late overtake in the final Formula One race of the year. Source: Newstalk ZB, 7 Dec 2026.
- **Labour wins NZ recount** — New Zealand's Labour Party wins a second election recount, while PM Luxon takes the finance job. Source: Newstalk ZB, 7 Dec 2026.

## Run it

`python3 main.py` writes the image to `/output/entry.png`
(or to `$MAKEFUN_OUTPUT_DIR/entry.png` when that variable is set).
Standard library only — no network, no Pillow at run time. The page
is drawn with a hand-built 5x7 bitmap font and encoded as PNG by
hand (zlib + struct).
