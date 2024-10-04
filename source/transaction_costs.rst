Transaction cost model and as percentage of gross revenue
=========================================================

For backtesting we used the default brokerage model in 
QuantConnect. This model is used to simulate the rules and fee
structures of a generic brokerage in backtesting and paper trading
environments. It supports various features such as handling splits,
order updates, and different time-in-force instructions. The model
does not apply slippage in backtests or paper trading, and it fills
market orders immediately and completely. The fee structure for
different asset classes is predefined, and trades settle immediately
with a margin account.

