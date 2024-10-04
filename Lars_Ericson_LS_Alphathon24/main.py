# region imports
from AlgorithmImports import *
from universe import NorthFieldUniverse, NorthFieldInvestableUniverse
from alpha import NorthFieldAlpha
from factor_definition import NorthFieldFactorDefinition
from factor_correlation import NorthFieldFactorCorrelation
from factor_exposure import NorthFieldFactorExposure
from datetime import timedelta
from collections import defaultdict
import numpy as np
# endregion

class LongShortStrategy(QCAlgorithm):
    def initialize(self):
        self.investable_universe = self.add_universe(NorthFieldAlpha, "InvestableUniverse", Resolution.DAILY, self._select)
        self.set_start_date(2017, 12, 17)
        self.set_end_date(2024, 7, 31)
        AUM = 100_000_000
        self.opening_prices = {}
        self.equity_over_time = defaultdict(float)
        self.set_cash(AUM)
        self.starting_cash = AUM
        self.set_time_zone("America/New_York")

        # To avoid "The security does not have an accurate price" errors:
        # If we still get them, the security is likely illiquid
        self.set_security_initializer(BrokerageModelSecurityInitializer(self.brokerage_model, FuncSecuritySeeder(self.get_last_known_prices)))
        # Properly initialize UniverseSettings
        self.universe_settings = UniverseSettings(
            resolution=Resolution.DAILY,
            leverage=1.0,
            fill_forward=True,
            extended_market_hours=False,
            minimum_time_in_universe=timedelta(days=1),
            data_normalization_mode=DataNormalizationMode.RAW
        )
        self.set_portfolio_construction(InsightWeightingPortfolioConstructionModel())
        self.alpha_values = {}
        self.strategy = 'Long Short Alpha'
        self.set_strategy_name()
        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol
        self.schedule.on(
            self.date_rules.week_end(),
            self.time_rules.after_market_open("SPY", 1),
            self.on_data_scheduled
        )

    def set_strategy_name(self):
        ss = str(self.strategy)
        sd = str(self.start_date)[0:10].replace('-','')
        se = str(self.end_date)[0:10].replace('-','')
        self.set_name(f"{ss} {sd}-{se}")

    def _select(self, data):
        # If there is no new data, we keep the universe unchanged
        if not data:
            return Universe.UNCHANGED
        self.alpha_values = {x.symbol: float(x.alpha) for x in data if x.alpha > 0}
        return list(self.alpha_values.keys())

    def on_data_scheduled(self):
        self.on_data(self.current_slice)

    def on_data(self, data):
        if not self.alpha_values:
            #self.debug(f'on_data: no changes')
            return

        n_keep = 10
        avs = list(sorted([(alpha, symbol) for symbol, alpha in self.alpha_values.items()]))
        avs = avs[-n_keep:]
        avg_alpha = 1.0/n_keep
        self.alpha_values = {y:avg_alpha for x,y in avs}
        
        def get_insight(symbol, alpha_value):
            return Insight.price(symbol, timedelta(days=7), InsightDirection.UP, weight=alpha_value)

        insights = [get_insight(symbol, avg_alpha) for alpha_value, symbol in avs] + \
                   [Insight.price(self.spy, timedelta(days=7), InsightDirection.DOWN, weight=1)]
        self.emit_insights(insights)
        self.alpha_values.clear()

    def on_securities_changed(self, changes):
        for security in changes.added_securities:
            self.set_holdings(security.Symbol, 1 / len(changes.added_securities))
        for security in changes.removed_securities:
            self.liquidate(security.Symbol)

    def on_end_of_algorithm(self):
        # Cancel all open orders before liquidation
        self.transactions.cancel_open_orders()
        self.debug("All open orders cancelled.")

        # Liquidate all positions
        self.liquidate()
        self.debug("All positions have been liquidated.")

        # Calculate the Calmar Ratio
        annualized_return = self.calculate_annualized_return()
        max_drawdown = self.calculate_max_drawdown()
        calmar_ratio = annualized_return / abs(max_drawdown)
        self.set_runtime_statistic("Calmar Ratio", round(calmar_ratio, 2))
        self.debug(f'Calmar Ratio: {calmar_ratio}')

    def calculate_annualized_return(self) -> float:
        starting_capital = self.starting_cash
        final_capital = self.portfolio.total_portfolio_value
        years = (self.end_date - self.start_date).days / 365.25
        return ((final_capital / starting_capital) ** (1 / years)) - 1

    def calculate_max_drawdown(self) -> float:
        peak = -float('inf')
        max_drawdown = 0.001
        for time, value in self.equity_over_time.items():
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak
            if drawdown > max_drawdown:
                max_drawdown = drawdown
        return max_drawdown
