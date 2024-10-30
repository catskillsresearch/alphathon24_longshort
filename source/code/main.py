# region imports
from AlgorithmImports import *
#from universe import NorthFieldUniverse, NorthFieldInvestableUniverse
from alpha import NorthFieldAlpha
#from factor_definition import NorthFieldFactorDefinition
#from factor_correlation import NorthFieldFactorCorrelation
#from factor_exposure import NorthFieldFactorExposure
from datetime import timedelta
from collections import defaultdict
import numpy as np
# endregion

def parse_date(date_str):
    return datetime.strptime(date_str, '%d-%b-%y').date()

in_sample_rebalance_dates = "27-Dec-17,24-Jan-18,21-Feb-18,21-Mar-18,18-Apr-18,16-May-18,13-Jun-18,11-Jul-18,8-Aug-18,5-Sep-18,3-Oct-18,31-Oct-18,28-Nov-18,26-Dec-18,23-Jan-19,20-Feb-19,20-Mar-19,17-Apr-19,15-May-19,12-Jun-19,10-Jul-19,7-Aug-19,4-Sep-19,2-Oct-19,30-Oct-19,27-Nov-19,25-Dec-19,22-Jan-20,19-Feb-20,18-Mar-20,15-Apr-20,13-May-20,10-Jun-20,8-Jul-20,5-Aug-20,2-Sep-20,30-Sep-20,28-Oct-20,25-Nov-20,23-Dec-20,20-Jan-21,17-Feb-21,17-Mar-21,14-Apr-21,12-May-21,9-Jun-21,7-Jul-21,4-Aug-21,1-Sep-21,29-Sep-21,27-Oct-21,24-Nov-21,22-Dec-21,19-Jan-22,16-Feb-22,16-Mar-22,13-Apr-22,11-May-22,8-Jun-22,6-Jul-22,3-Aug-22,31-Aug-22,28-Sep-22,26-Oct-22,23-Nov-22,21-Dec-22,18-Jan-23,15-Feb-23,15-Mar-23,12-Apr-23,10-May-23,7-Jun-23,5-Jul-23,2-Aug-23,30-Aug-23,27-Sep-23,25-Oct-23,22-Nov-23,20-Dec-23,17-Jan-24,14-Feb-24,13-Mar-24,10-Apr-24,8-May-24,5-Jun-24,3-Jul-24,31-Jul-24"
out_of_sample_rebalance_dates = "13-Aug-14,10-Sep-14,8-Oct-14,5-Nov-14,3-Dec-14,31-Dec-14,28-Jan-15,25-Feb-15,25-Mar-15,22-Apr-15,20-May-15,17-Jun-15,15-Jul-15,12-Aug-15,9-Sep-15,7-Oct-15,4-Nov-15,2-Dec-15,30-Dec-15,27-Jan-16,24-Feb-16,23-Mar-16,20-Apr-16,18-May-16,15-Jun-16,13-Jul-16,10-Aug-16,7-Sep-16,5-Oct-16,2-Nov-16,30-Nov-16,28-Dec-16,25-Jan-17,22-Feb-17,22-Mar-17,19-Apr-17,17-May-17,14-Jun-17,12-Jul-17,9-Aug-17,6-Sep-17,4-Oct-17,1-Nov-17,29-Nov-17,27-Dec-17,24-Jan-18,21-Feb-18,21-Mar-18,18-Apr-18,16-May-18,13-Jun-18,11-Jul-18,8-Aug-18,5-Sep-18,3-Oct-18,31-Oct-18,28-Nov-18,26-Dec-18,23-Jan-19,20-Feb-19,20-Mar-19,17-Apr-19,15-May-19,12-Jun-19,10-Jul-19,7-Aug-19,4-Sep-19,2-Oct-19,30-Oct-19,27-Nov-19,25-Dec-19,22-Jan-20,19-Feb-20,18-Mar-20,15-Apr-20,13-May-20,10-Jun-20,8-Jul-20,5-Aug-20,2-Sep-20,30-Sep-20,28-Oct-20,25-Nov-20,23-Dec-20,20-Jan-21,17-Feb-21,17-Mar-21,14-Apr-21,12-May-21,9-Jun-21"

class LongShortStrategy(QCAlgorithm):
    def initialize(self):
        self.investable_universe = self.add_universe(NorthFieldAlpha, "InvestableUniverse", Resolution.DAILY, self._select)
        in_sample = False
        if False:  # Test
            self.set_start_date(2017, 12, 27)
            self.set_end_date(2018, 1, 24)
            self.rebalance_dates = set([parse_date(x) for x in "27-Dec-17,24-Jan-18,21-Feb-18".split(',')])
        elif in_sample: #IS
            self.set_start_date(2017, 12, 16)
            self.set_end_date(2024, 7, 31)
            self.rebalance_dates = set([parse_date(x) for x in in_sample_rebalance_dates.split(',')])
        else: #OOS
            self.set_start_date(2014, 8, 13)
            self.set_end_date(2021, 6, 9)
            self.rebalance_dates = set([parse_date(x) for x in out_of_sample_rebalance_dates.split(',')])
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
        #self.set_portfolio_construction(InsightWeightingPortfolioConstructionModel())
        self.alpha_values = {}
        self.strategy = 'Long Short Alpha'
        self.set_strategy_name()

        # Rebalance every 28 days, per the spreadsheet
        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol

        # Create a date rule that specifies the 10th day of each month.
        self.custom_date_rule = FuncDateRule(
            name="use_rebalance_dates", 
            get_dates_function=lambda start, end: self.rebalance_dates
        ) 
        self.schedule.on(
          self.date_rules.every_day(),
            self.time_rules.after_market_open("SPY", 1),
            self.on_data_scheduled
        )

    def custom_date_rule(self):
        # Custom date rule to check if today is a rebalance date
        return lambda date: date.date() in self.rebalance_dates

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

        # Only rebalance on spreadsheet dates
        current_date = self.Time.date()
        self.debug(f"current_date {str(current_date)} {type(current_date)}")
        if current_date not in self.rebalance_dates:
            return

        if not self.alpha_values:
            #self.debug(f'on_data: no changes')
            return

        n_keep = 10
        avs = list(sorted([(alpha, symbol)
                           for symbol, alpha in self.alpha_values.items()
                           if symbol.value != 'SPY']))
        avs = avs[-n_keep:]
        avg_alpha = 1.0/n_keep
        self.alpha_values = {y:avg_alpha for x,y in avs}

        # 100/100/100 rebalanced monthly
        margining_factor = 0.9
        targets = [PortfolioTarget(symbol, margining_factor*avg_alpha)
                   for alpha_value, symbol in avs] + \
                  [PortfolioTarget(self.spy, -1*margining_factor)]
        self.set_holdings(targets, liquidate_existing_holdings = True)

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
