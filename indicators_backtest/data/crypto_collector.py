import csv
import pytz
from datetime import datetime
from aiohttp import ClientSession
from asyncio import run
from asyncio import ensure_future
from asyncio import gather
from asyncio import sleep as async_sleep
import aiofiles
import traceback
from functools import partial
import requests


class GenSmallDataBase:
    def __init__(self) -> None:
        
        self._script_name = "gen_small_database"
        self.interval = '1h'

    async def __get_historical_candles_by_symbol(
            self,
            session:ClientSession,
            symbol:str,
            start_time:float,
            end_time:float,
            ):
        base_url = "https://fapi.binance.com"
        endpoint = "fapi/v1/klines"
        url = "{}/{}".format(base_url,endpoint)
        params = {
            "interval":self.interval,
			"symbol":symbol.upper(),
			"limit":1000,
			"startTime":int(start_time),
			"endTime":int(end_time)
        }

        last_candle = []
        candles = []
        break_cycle = False
        
        iterations = int(((end_time - start_time)/1000)*60)

        for _ in range(iterations):
            
            if break_cycle: break

            async with session.get(url=url,params=params) as response:
                status_code = response.status
                try:
                    response = await response.json()
                    if status_code!=200:
                        message = "function: {} error: {} ".format(
                                "_get_futures_symbols",
                                "exchange info request failed"
                            )
                        
                        print(" system: {} , log - {} ".format(f"{self._script_name}-collector",message))
                except Exception as e:
                    print(e," ",str(traceback.print_exc()))
                    response = await response.json()
                else:
                    klines = response
                    # print(response)
                    print(datetime.fromtimestamp(int(klines[-1][6])/1000, tz=pytz.UTC),'-----')
                    if set(last_candle)==set(klines[-1]):
                        break_cycle = True
                    else:
                        candles+=klines
                        break_cycle = True
                        if end_time>klines[-1][6]:
                            last_candle = klines[-1]
                            params["startTime"] = klines[-1][6]
                            break_cycle = False
            
            await async_sleep(0.1)

        return candles

    async def save_candles(self,candles,file_path:str):
        dtype_format = [int,float,float,float,float,float,int,float,int,float,float,float]
        async with aiofiles.open(file_path, mode='w', newline='') as csvfile:
            csv_writer = csv.writer(csvfile)
            header_row = ["Timestamp", "Open", "High", "Low", "Close", "Volume", "CloseTime", "QuoteAssetVolume", "NumberOfTrades", "TakerBuyBaseAssetVolume", "TakerBuyQuoteAssetVolume", "Ignore"]
            await csv_writer.writerow(header_row)
            for candle in candles:
                candle = [dtype_format[idx](candle[idx]) for idx in range(len(dtype_format))]
                await csv_writer.writerow(candle)

    async def get_historical_candles(self,symbols:str):
        __get_historical_candles = self.__get_historical_candles_by_symbol
        async with ClientSession() as session:
            tasks = [ensure_future(partial(
                __get_historical_candles,
                session,
                symbol,
                start_time=0,
                end_time=datetime.now(tz=pytz.UTC).timestamp()*1000 
                )()) for symbol in symbols]
            
            candles = await gather(*tasks)
        
        save_candles = self.save_candles

        tasks = [ensure_future(partial(save_candles,candle,f"{symbols[idx]}_{self.interval}.csv")()) for idx,candle in enumerate(candles)]

        await gather(*tasks)

    async def __call__(self,symbols:list):
        self.get_historical_candles(symbols=symbols)
    
if __name__ == "__main__":

    _ = GenSmallDataBase()
    base_url = "https://fapi.binance.com"
    endpoint = "/fapi/v1/exchangeInfo"
    url = f"{base_url}{endpoint}"

    try:
        response = requests.get(url)
        response.raise_for_status()  # Raise an error for bad responses (4xx or 5xx)

        data = response.json()

        symbols = [entry['symbol'] for entry in data['symbols']]

    except requests.exceptions.HTTPError as errh:
        print(f"HTTP Error: {errh}")
    except requests.exceptions.ConnectionError as errc:
        print(f"Error Connecting: {errc}")
    except requests.exceptions.Timeout as errt:
        print(f"Timeout Error: {errt}")
    except requests.exceptions.RequestException as err:
        print(f"Request Exception: {err}")

    # for symbol in symbols:
    run(_.get_historical_candles(symbols=["SOLUSDT", "BTCUSDT"]))