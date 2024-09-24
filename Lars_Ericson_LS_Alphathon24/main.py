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
        self.set_start_date(2020,1,1)
        self.set_end_date(2020,2,1)
        self.set_cash(100_000_000)

        # Properly initialize UniverseSettings
        universe_settings = UniverseSettings(
            resolution=Resolution.DAILY,
            leverage=1.0,
            fill_forward=True,
            extended_market_hours=False,
            minimum_time_in_universe=timedelta(days=1),
            data_normalization_mode=DataNormalizationMode.RAW
        )

        self.investable_universe = self.add_universe(NorthFieldInvestableUniverse, "InvestableUniverse", Resolution.DAILY, self._select)
        self.alpha_symbol = self.add_data(NorthFieldAlpha, 'NorthFieldAlpha', Resolution.DAILY).symbol
        
        df_alpha = self.history(self.alpha_symbol, datetime(2019,12,25), datetime(2020,2,1))
        self.debug('alpha available for: ' + ', '.join([str(x)[0:10] for x in df_alpha.reset_index().time.unique()]))

        self.set_portfolio_construction(InsightWeightingPortfolioConstructionModel())
        self.changes = None
        self.debug('initialized')

    def _select(self, data):
        U = [x.symbol for x in data]
        self.debug(f'_select {len(U)}')
        return U

    def on_data(self, data):
        if self.changes is None:
            self.debug(f'on_data: no changes')
            return

        # Access the current trading day
        trading_day = self.trading_calendar.get_trading_day()

        if not data.contains_key(self.alpha_symbol):
            # Print the business day status
            self.debug(f"No data available for {self.alpha_symbol} on day {trading_day.date} is business day: {trading_day.business_day}")
            return
        else:
           self.debug(f"Data is available for {self.alpha_symbol} on day {trading_day.date} is business day: {trading_day.business_day}")

        self.debug(f'on_data: {len(self.changes.added_securities)} securities')
        self.debug(f'on_data: data count {data.count}')
        insights = []
        for security in self.changes.added_securities:
            self.debug(f'on_data: symbol {security.symbol}')
            if data.contains_key(security.symbol):
                alpha_value = data[self.alpha_symbol].get(security.symbol, None)
                self.debug(f'on_data: {self.alpha_symbol} {alpha_value}')
                if alpha_value is not None:
                    if alpha_value > 0:
                        insights.append(Insight.price(security.symbol, timedelta(days=1), InsightDirection.UP, alpha_value))
                    elif alpha_value < 0:
                        insights.append(Insight.price(security.symbol, timedelta(days=1), InsightDirection.DOWN, abs(alpha_value)))

        if insights:
            self.emit_insights(*insights)

        self.changes = None

    def on_securities_changed(self, changes):
        self.changes = changes
