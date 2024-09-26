# region imports
from AlgorithmImports import *
# endregion

class NorthFieldAlpha(PythonData):
    def get_source(self, config: SubscriptionDataConfig, date: Union[datetime, datetime.date], is_live_mode: bool) -> SubscriptionDataSource:
        return SubscriptionDataSource(
            f"Alphas/Alphas {date.strftime('%Y%m%d')}.txt",
            SubscriptionTransportMedium.OBJECT_STORE,
            FileFormat.CSV
        )

    def reader(self, config: SubscriptionDataConfig, line: str, date: Union[datetime, datetime.date], is_live_mode: bool) -> BaseData:
        if not line[0].isdigit():
            return None
        data = line.split('|')
        asset = NorthFieldAlpha()
        asset.symbol = SecurityDefinitionSymbolResolver.get_instance().cusip(data[0], date)
        if not asset.symbol:
            return None
        asset.name = data[1]
        try:
            asset.alpha = float(data[2])
            asset.market_cap = float(data[3])
        except ValueError:
            return None
        asset.end_time = date + timedelta(days=1)  # Set end_time to the next day to avoid look-ahead bias
        return asset

