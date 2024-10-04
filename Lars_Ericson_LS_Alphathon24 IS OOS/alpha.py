# region imports
from AlgorithmImports import *
# endregion

class NorthFieldAlpha(PythonData):

    def get_source(self, config, date, is_live):
        dstr = date.strftime('%Y%m%d')
        return SubscriptionDataSource(
            f"Alphas/Alphas {dstr}.txt",
            SubscriptionTransportMedium.OBJECT_STORE,
            FileFormat.CSV
        )

    def reader(self, config, line, date, is_live):
        if not line[0].isdigit():
            return None
        data = [x for x in line.split('|') if x.strip()]
        if len(data) < 4:  # 3rd and 4th fields can be empty in the data file.
            return None
        symbol = SecurityDefinitionSymbolResolver.get_instance().cusip(data[0], date)
        if not symbol:
            return None
        asset = NorthFieldAlpha()
        asset.symbol = symbol
        asset.name = data[1]
        asset.alpha = float(data[2])
        asset.market_cap = float(data[3])
        asset.end_time = date #+ timedelta(1)
        return asset
