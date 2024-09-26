# region imports
from AlgorithmImports import *
from universe import NorthFieldUniverse, NorthFieldInvestableUniverse
from alpha import NorthFieldAlpha
from factor_definition import NorthFieldFactorDefinition
from factor_correlation import NorthFieldFactorCorrelation
from factor_exposure import NorthFieldFactorExposure
from datetime import timedelta
# endregion

class LongShortStrategy(QCAlgorithm):
    def initialize(self):
        self.set_start_date(2018, 1, 1)
        self.set_cash(100_000_000)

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

        self.alpha_values = {}
        self.investable_universe = self.add_universe(NorthFieldAlpha, "InvestableUniverse", Resolution.DAILY, self._select)
        self.set_portfolio_construction(InsightWeightingPortfolioConstructionModel())

    def _select(self, data):
        # If there is no new data, we keep the universe unchanged
        if not data:
            return Universe.UNCHANGED
        self.alpha_values = {x.symbol: x.alpha for x in data}
        self.debug(f'_select {len(self.alpha_values)}')
        return list(self.alpha_values.keys())

    def on_data(self, data):
        if not self.alpha_values:
            self.debug(f'on_data: no changes')
            return

        def get_insight(symbol, alpha_value):
            if alpha_value > 0:
                return Insight.price(symbol, timedelta(days=1), InsightDirection.UP, weight=alpha_value)
            if alpha_value < 0:
                return Insight.price(symbol, timedelta(days=1), InsightDirection.DOWN, weight=abs(alpha_value))
            return Insight.price(symbol, timedelta(days=1), InsightDirection.FLAT)

        self.emit_insights([get_insight(symbol, alpha_value) for symbol, alpha_value in self.alpha_values.items()])   

        self.alpha_values.clear()
