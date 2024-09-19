# Design a Long-Short Portfolio Strategy that Accurately Reflects Stock Selection Skill

## Goal

At all times the portfolio needs to be 100% long, 100% short and 100% in cash (so you are fully invested at all times).  ie the weights of the holdings must sum to 100% at all times,

You are given a set of alphas.  But these are at a stock level, you can think of them as your company's best work on individual stock ranking.  
Participants should develop a portfolio construction methodology designed to maximise the effect of the alphas on the portfolio’s performance, and generate the 4-weekly returns to the portfolio (net of the estimated transaction and shorting costs) over the whole period. Participants should bear in mind that the alphas are, as always, noisy estimates of the expected returns; they are NOT precise values.  

In other words you want as much of the return to be driven by the alpha scores and as little as possible from other unintended bets.   Remember that every position will have only a very small part of the return to that holding driven by the alpha, there are market, sector, country, currency, style, size, and so on divers of return.  Possibly all of these are going to be correlated to each other, perhaps to the alpha itself.

There are costs to trading, you can view these as a negative return and can also be viewed as an unintended bet. It is clearly a poor solution if the total return from the alpha is dominated by the (negative) return from trading

This is NOT about a dynamic weighting of S&P 500 constituents. This is basically a Mid-Cap portfolio, and you are only allowed to hold the stocks in the Investable Universe, which excludes the larger constituents of the S&P 500.

Running a Long-only portfolio clearly limits the extent to which a manager can diversify away unintended bets.  However, in a Long-Short case, there is far more scope to do so.  I would stress that this exercise is not about getting the best returns, it is about reflecting the manager's stock selection skill - as represented by the alphas - in the portfolio's performance most accurately.  If the alphas turn out to be wrong, the performance will be poor.  Producing a higher return by making, for example, your own market timing bets, based on some algorithm you develop, will only diminish the extent to which the alphas are reflected.

## Investible universe

The Investable Universe is updated annually - hence the 7 sets of investable stocks.
You are NOT allowed to hold any stock that is not in the Investable Universe at the time.

## Initial capital

And the initial capital is $100 million, not $1 billion.

## Transaction costs

You will need to write your own code to calculate transaction costs and shorting as whenever you rebalance.

## Example notebooks

* Imports all the Northfield data available and prints data frames for you to explore. Prices for the assets found are also imported in parallel.
- [Project](https://www.quantconnect.com/terminal/processCache/?request=embedded_backtest_34239c5410d9d9b4ebf4fa318b4bef5e.html)
