import pandas as pd
from ta.momentum import StochRSIIndicator as TAStochRSIIndicator
from utils.logger import Logger

class StochRSIIndicator:
    def __init__(
        self,
        logger: Logger,
        window: int = 14,
        smooth1: int = 3,
        smooth2: int = 3,
        signal_conditions: dict = None
    ):
        """
        Initializes the Stochastic RSI Indicator.

        :param logger: Instance of Logger for logging messages.
        :param window: Window length for Stochastic RSI calculation.
        :param smooth1: First smoothing window.
        :param smooth2: Second smoothing window.
        :param signal_conditions: Dictionary containing buy/sell signal conditions.
        """
        self.logger = logger
        self.window = window
        self.smooth1 = smooth1
        self.smooth2 = smooth2
        self.signal_conditions = signal_conditions

    def calculate(
        self,
        data: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Calculates the Stochastic RSI indicator and adds it to the DataFrame.

        :param data: Pandas DataFrame containing historical price data with a 'close' column.
        :return: DataFrame with added Stochastic RSI columns.
        """
        self.logger.log("Calculating Stochastic RSI indicator", "INFO")
        try:
            if 'close' not in data.columns:
                raise KeyError("The DataFrame must contain a 'close' column.")

            self.logger.log("Starting Stochastic RSI calculation", "DEBUG")
            stoch_rsi = TAStochRSIIndicator(
                close=data['close'],
                window=self.window,
                smooth1=self.smooth1,
                smooth2=self.smooth2
            )
            data['stochrsi'] = stoch_rsi.stochrsi()
            data['stochrsi_k'] = stoch_rsi.stochrsi_k()
            data['stochrsi_d'] = stoch_rsi.stochrsi_d()
            self.logger.log("Stochastic RSI calculation completed successfully", "INFO")
            return data
        except KeyError as ke:
            self.logger.log(f"Key Error: {ke}", "ERROR")
            raise
        except Exception as e:
            self.logger.log(f"Error calculating Stochastic RSI: {e}", "ERROR")
            raise

    def get_signals(
        self,
        data: pd.DataFrame
    ):
        """
        Generates buy and sell signals based on StochRSI thresholds.

        :param data: DataFrame containing calculated StochRSI values.
        :return: List of signals (e.g., 'buy', 'sell', or None).
        """
        if 'stochrsi_k' not in data.columns:
            raise KeyError("The DataFrame must contain 'stochrsi_k' column for signal generation.")

        signals = [None] * len(data)
        for i in range(1, len(data)):
            stochrsi_k_curr = data['stochrsi_k'].iloc[i]
            stochrsi_k_prev = data['stochrsi_k'].iloc[i - 1]
            buy_threshold = self.signal_conditions.get("buy", {}).get("value", 0.20)
            sell_threshold = self.signal_conditions.get("sell", {}).get("value", 0.80)
            if (
                self.signal_conditions.get("buy", {}).get("type") == "cross_above"
                and stochrsi_k_curr > buy_threshold
                and stochrsi_k_prev <= buy_threshold
            ):
                signals[i] = 1
            elif (
                self.signal_conditions.get("sell", {}).get("type") == "cross_below"
                and stochrsi_k_curr < sell_threshold
                and stochrsi_k_prev >= sell_threshold
            ):
                signals[i] = -1
        return signals
