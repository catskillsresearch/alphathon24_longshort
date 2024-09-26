# region imports
from AlgorithmImports import *
from alpha import NorthFieldAlpha
# endregion

# Documentation:
# - README: https://www.dropbox.com/scl/fi/5lubbi4p7b9art7ig73v6/read-me.docx?rlkey=bwvgomxo4b1kh3dtkzf8mvdtm&st=bz0ja53n&dl=0
# - Flat File description: https://www.dropbox.com/scl/fi/s5mgdu69lw7ef5k6wfs00/Flat-File-description-FF_-prefix.pdf?rlkey=uywqpaw8wvpw26no3isomqn5y&st=h0waii0g&dl=0

# Demo 4: Top 10 based on Alpha
class NorthFieldDemoAlgorithm(QCAlgorithm):

    def initialize(self):
        self.set_start_date(2017, 12, 20)
        self.set_end_date(2018, 1,10)
        self.set_cash(100_000_000)
        self.universe_settings.resolution = Resolution.MINUTE

        # Add alpha universe.
        self._universe = self.add_universe(NorthFieldAlpha, 'NorthFieldAlpha', Resolution.DAILY, self._select_assets)

        spy = Symbol.create("SPY", SecurityType.EQUITY, Market.USA)
        self.schedule.on(self.date_rules.every_day(spy), self.time_rules.after_market_open(spy, 30), self.rebalance)

    def _select_assets(self, data):
        d1 = sorted(data, key=lambda x: x.alpha, reverse=True)
        self.symbol_to_alpha = {x.symbol: x.alpha for x in d1}
        data = d1[:5]+d1[-5:]
        self.debug(f'selection {len(data)}')

        return [x.symbol for x in data]

    def _select_assets1(self, data):
        data = list(sorted(data, key=lambda x: x.alpha, reverse=True))
        self.symbol_to_alpha = {x.symbol: x.alpha for x in data}
        width = 10
        return [x.symbol for x in data[0:width] + data[-width:]]

    def on_securities_changed(self, changes):
        for security in changes.removed_securities:
            self.liquidate(security.symbol)

    def rebalance(self):
        self.debug(f'rebalance {len(self.active_securities.keys)}')
        try:
            x = len(self.symbol_to_alpha)
        except:
            return

        weight = {}
        sum_weight_long = 0
        sum_weight_short = 0
        for key in self.active_securities.keys:
            alpha = self.symbol_to_alpha[key]
            if alpha > 0:
                sum_weight_long += alpha
            else:
                sum_weight_short += alpha
            weight[key] = alpha

        for key in self.active_securities.keys:
            alpha = self.symbol_to_alpha[key]
            if alpha > 0:
                weight[key] = weight[key] / sum_weight_long
            else:
                weight[key] = - weight[key] / sum_weight_short
            self.debug(f'weight {key} = {weight[key]}')

        self.set_holdings([PortfolioTarget(key, weight[key]) for key in self.active_securities.keys])

    def rebalance1(self):
        long_symbols = [symbol for symbol in self.active_securities if self.symbol_to_alpha[symbol] > 0]
        long_alphas = [self.symbol_to_alpha[symbol] for symbol in long_symbols]
        sum_long_alphas = sum(long_alphas)
        long_weights = [PortfolioTarget(symbol, alpha/sum_long_alphas) for symbol, alpha in zip(long_symbols, long_alphas)]

        short_symbols = [symbol for symbol in self.active_securities if self.symbol_to_alpha[symbol] < 0]
        short_alphas = [-self.symbol_to_alpha[symbol] for symbol in short_symbols]
        sum_short_alphas = sum(short_alphas)
        short_weights = [PortfolioTarget(symbol, -alpha/sum_short_alphas) for symbol, alpha in zip(short_symbols, short_alphas)]

        self.set_holdings(long_weights + short_weights)
	
