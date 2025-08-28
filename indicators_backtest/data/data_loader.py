import pandas as pd
from utils.logger import Logger

class DataLoader:
    def __init__(self, logger: Logger):
        self.logger = logger

    def load_data(self, timeframe: str) -> pd.DataFrame:
        file_path = f"data/BTCUSDT_{timeframe}.csv"
        try:
            self.logger.log(f"Loading data from {file_path}", "INFO")
            data = pd.read_csv(file_path, parse_dates=['Timestamp'])
            data.set_index('Timestamp', inplace=True)
            data.rename(columns={'Close': 'close'}, inplace=True)
            self.logger.log(f"Data loaded successfully for timeframe: {timeframe}", "INFO")
            return data
        except Exception as e:
            self.logger.log(f"Error loading data: {e}", "ERROR")
            raise
