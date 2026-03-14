# Analysis Write-Up — Trader Performance vs Market Sentiment
**PrimeTrade.ai Assignment**

## Methodology

### Data Preparation
I worked with two datasets — the Bitcoin Fear & Greed Index (2,644 rows, 
covering Feb 2018 to May 2025) and Hyperliquid trader data (211,224 trades 
from 32 traders, covering May 2023 to May 2025).

While loading the trader data, I noticed a data quality issue — the timestamp 
column was storing imprecise values, which made it look like all 211,224 trades 
happened on just 7 days. I fixed this by using a different date column 
(Timestamp IST) which had the correct dates in DD-MM-YYYY format. After the 
fix, the data correctly showed 480 trading days.

Both datasets were then joined by date, giving 479 days where both trader 
activity and sentiment data were available.

Both datasets were joined on date using an inner merge, yielding **479 matched
trading days**. Key metrics engineered from raw data:

| Metric | Method |
|--------|--------|
| Daily PnL per trader | Sum of `Closed PnL` per (date, Account) |
| Win Rate | Count(Closed PnL > 0) / Count(closing trades) |
| Implied Leverage | abs(Start Position) / Size USD, clipped at 100x |
| Long/Short Ratio | Long-direction trades / Short-direction trades |
| Trade Frequency | Count of all trade rows per day |
| Net PnL | Daily PnL − abs(Fees) |

---

## Part B — Key Findings

### Q1: Does performance differ between Fear vs Greed days?

**Yes — significantly .**

| Metric | Fear Days | Greed Days |
|--------|-----------|------------|
| Avg Daily PnL | ~$36,892 | ~$11,141 |
| Avg Win Rate | ~87.6% | ~81.2% |
| % Losing Days (drawdown proxy) | Lower | Higher |

Fear days produced about 3.3x more profit than Greed days ($36,892 vs $11,141 
average daily PnL). The main reason is that traders were much more active during 
fear — they made around 680 trades per day compared to just 261 on Greed days. 

These traders make most of their money when the market is 
panicking, not when everyone is feeling good. This suggests that these traders tend to go against the crowd — they step in 
and trade more when others are scared, instead of following the hype when 
markets are doing well.

### Q2: Do traders change behavior based on sentiment?

**Yes — across every behavioral metric measured.**

| Behavior | Fear | Greed | Direction |
|----------|------|-------|-----------|
| Avg Leverage | ~27.7x | ~15.9x | ↑ during Fear |
| Trades per Day | ~680 | ~261 | ↑ during Fear |
| Long/Short Ratio | ~3.84 | ~1.94 | More long during Fear |
| Avg Trade Size | ~$7,298 | ~$7,153 | Similar |

**Correlation with FG Index value :**
- Leverage: r = −0.167, p < 0.001 
- Trade Count: r = −0.245, p < 0.0001 
- Long/Short Ratio: r = −0.109, p = 0.032 

As sentiment turns greedy, traders become less active, use less leverage,
and reduce their long bias. During fear, the opposite holds true.

---

### Q3: Trader Segments

**a) — High Leverage vs Low Leverage**
I split traders into two groups based on how much leverage they typically use. 
Interestingly, traders who used higher leverage did not always make more money. 
This tells us that just using more leverage is not enough — what matters more 
is when you use it and how you manage your risk.

**b) — Frequent vs Infrequent Traders**
Traders who traded more often made significantly more money overall. This makes 
sense — if you have a winning strategy, doing it more times adds up. Traders 
who traded less showed more unpredictable results, sometimes winning big and 
sometimes losing big on individual trades.

**c) — Consistent Winners vs Inconsistent Traders**
I defined a consistent winner as someone who had both a above-average win rate 
AND made overall profit. These traders not only won more often but also used 
leverage more carefully. This confirms that being disciplined and consistent 
beats being aggressive and unpredictable.

**Bonus — Clustering Traders into 3 Personality Types (KMeans)**
Using a machine learning clustering algorithm, I grouped all traders into 
3 types based on their behavior:
- **High Performer** — makes the most profit, trades frequently, keeps 
  leverage under control
- **Aggressive Trader** — uses the highest leverage, results are up and 
  down a lot
- **Cautious Trader** — trades less often, smaller positions, lower overall 
  profit but more stable

### Q4: Insights by Charts

**Insight 1 — Traders make most of their money during Fear periods**
*(Chart: timeseries_pnl_fg.png)*
When I plotted profit over time and highlighted the fear periods in red, 
the profit spikes clearly lined up with the fearful market days. In other 
words, this group of traders earns the bulk of their profits when the market 
is panicking — not when everything is going up and people are excited.

**Insight 2 — When fear rises, traders use more leverage (which is risky)**
*(Chart: scatter_leverage_fg.png)*
The data shows a clear pattern — the more fearful the market, the higher 
the leverage traders used. While this helped them make more profit on winning 
trades, it also means they were taking on much more risk of getting liquidated. 
This is a double-edged sword that traders need to be careful about.

**Insight 3 — Which coin you trade matters more during certain market moods**
*(Chart: heatmap_coin_sentiment.png)*
Not all coins behave the same way across different sentiment conditions. 
For example, coins like HYPE and BTC had consistently high win rates whether 
the market was fearful or greedy. Other coins saw their win rates drop 
significantly during Greed periods. This is useful — it tells traders which 
coins are safer bets depending on the current market mood.

## Part C — Strategy Recommendations

### Rule 1: Use Less Leverage When the Market is Fearful
During fear periods, traders were using an average of 27x leverage compared 
to just 16x during calm or greedy markets. While this sometimes paid off, 
it also meant much bigger losses on bad days.

**What to do:** When the Fear & Greed Index drops below 30 (meaning the 
market is very fearful), limit your leverage to a maximum of 15x. This way 
you are still in the market and can profit from the volatility, but you are 
not risking everything on a single bad move.

### Rule 2: Trade More During Fear — But Only If You Already Trade a Lot
The data showed that fear days had 2.6x more trades and 3.3x more profit 
than greed days. However, this only worked well for traders who already had 
a high trade count and a tested strategy.

**What to do:** If the Fear & Greed Index is below 40 and you are someone 
who trades frequently, you can increase how often you trade by up to 1.5x 
your normal amount. But if you are someone who trades occasionally, do not 
suddenly start trading more just because the market is fearful — it is likely 
to do more harm than good without the experience to back it up.

## Bonus — Predictive Model

A Random Forest classifier was trained to predict next-day profitability
(profitable/losing) using sentiment and behavioral features with time-based
train/test split (80/20).

**Features used:** FG value, avg leverage, trade count, win rate, long/short
ratio, trade size, net PnL, plus 1-day lag features for FG value, total PnL,
leverage, and trade count.

The most important predictive features were today's net PnL and trade count,
followed by the FG index value — confirming that sentiment is a meaningful
signal for next-day performance, even in a small dataset of 32 traders.

