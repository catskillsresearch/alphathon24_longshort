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
        self.set_start_date(2018, 1, 1)
        self.set_end_date(2018, 1, 15)
        AUM = 100_000_000
        self.stop_loss_pct = 0
        self.stop_loss_factor = (1.-self.stop_loss_pct/100.0)
        self.opening_prices = {}
        self.equity_over_time = defaultdict(float)
        self.set_cash(AUM)
        self.starting_cash = AUM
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

    def set_strategy_name(self):
        ss = str(self.strategy)
        if self.stop_loss_pct > 0:
            sl = f" Stop loss {self.stop_loss_pct}%"
        else:
            sl = ''
        sd = str(self.start_date)[0:10].replace('-','')
        se = str(self.end_date)[0:10].replace('-','')
        self.set_name(f"{ss}{sl} {sd}-{se}")

    def _select(self, data):
        # If there is no new data, we keep the universe unchanged
        if not data:
            return Universe.UNCHANGED
        self.alpha_values = {x.symbol: float(x.alpha) for x in data}
        avs = list(sorted([(float(x.alpha), x.symbol) for x in data]))
        avs_pos = np.array(list(reversed(sorted([(alpha, x) for alpha,x in avs if alpha > 0])))[0:5])
        avs_neg = np.array(list(reversed(sorted([(-alpha, x) for alpha,x in avs if alpha < 0])))[0:5])
        avs_pos[:,0] /= np.sum(avs_pos[:,0])
        avs_neg[:,0] *= -1/np.sum(avs_neg[:,0])
        self.alpha_values = {y: x for x,y in avs_pos.tolist() + avs_neg.tolist()}
        n_chosen = len(self.alpha_values)
        self.debug(f'picked {n_chosen} securities')
        return list(self.alpha_values.keys())

    def on_data(self, data):
        if not self.alpha_values:
            #self.debug(f'on_data: no changes')
            return

        def get_insight(symbol, alpha_value):
            if alpha_value > 0:
                return Insight.price(symbol, timedelta(days=1), InsightDirection.UP, weight=alpha_value)
            if alpha_value < 0:
                return Insight.price(symbol, timedelta(days=1), InsightDirection.DOWN, weight=abs(alpha_value))
            return Insight.price(symbol, timedelta(days=1), InsightDirection.FLAT)

        self.emit_insights([get_insight(symbol, alpha_value) for symbol, alpha_value in self.alpha_values.items()])   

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
