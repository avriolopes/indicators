from typing import Any
import pandas as pd
from ta.trend import MACD
from utils.logger import Logger

class MACDIndicator:
    def __init__(
        self,
        logger: Logger,
        fast_period: int = 12,
        slow_period: int = 26,
        signal_period: int = 9,
        signal_conditions: dict = None
    ):
        """
        Initializes the MACD Indicator.

        :param logger: Instance of Logger for logging messages.
        :param fast_period: Fast EMA period.
        :param slow_period: Slow EMA period.
        :param signal_period: Signal line period.
        :param signal_conditions: Dictionary containing buy/sell signal conditions.
        """
        self.logger = logger
        self.fast_period = fast_period
        self.slow_period = slow_period
        self.signal_period = signal_period
        self.signal_conditions = signal_conditions or {}

    def calculate(
        self,
        data: pd.DataFrame
    ) -> pd.DataFrame:
        
        self.logger.log("Calculating MACD indicator", "INFO")
        try:
            if 'close' not in data.columns:
                raise KeyError("The DataFrame must contain a 'close' column.")
            
            self.logger.log(f"Input data for MACD calculation: {data.head()}", "DEBUG")
            macd = MACD(
                close=data['close'],
                window_slow=self.slow_period,
                window_fast=self.fast_period,
                window_sign=self.signal_period
            )
            data['macd'] = macd.macd()
            data['macd_signal'] = macd.macd_signal()
            data['macd_diff'] = macd.macd_diff()
            
            self.logger.log(
                f"MACD columns added: {data[['macd', 'macd_signal', 'macd_diff']].head()}",
                "DEBUG"
            )
            return data
        
        except KeyError as ke:
            self.logger.log(f"Key Error: {ke}", "ERROR")
            raise
        except Exception as e:
            self.logger.log(f"Error calculating MACD: {e}", "ERROR")
            raise

    def get_signals(
        self,
        data: pd.DataFrame
    ):
        """
        Generates buy and sell signals based on MACD crossovers.

        :param data: DataFrame containing calculated MACD and signal line values.
        :return: List of signals (e.g., 'buy', 'sell', or None).
        """
        if 'macd' not in data.columns or 'macd_signal' not in data.columns:
            raise KeyError("The DataFrame must contain 'macd' and 'macd_signal' columns for signal generation.")

        signals = [None] * len(data)
        for i in range(1, len(data)):
            macd_curr = data['macd'].iloc[i]
            macd_prev = data['macd'].iloc[i - 1]
            signal_curr = data['macd_signal'].iloc[i]
            signal_prev = data['macd_signal'].iloc[i - 1]
            if (
                self.signal_conditions.get("buy", {}).get("type") == "cross_above"
                and macd_curr > signal_curr
                and macd_prev <= signal_prev
            ):
                signals[i] = 1
            elif (
                self.signal_conditions.get("sell", {}).get("type") == "cross_below"
                and macd_curr < signal_curr
                and macd_prev >= signal_prev
            ):
                signals[i] = -1
        return signals
