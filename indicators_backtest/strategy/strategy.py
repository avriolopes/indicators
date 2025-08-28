from indicators.init import IndicatorFactory

class Strategy:
    def __init__(self, logger, data, config):
        """
        Initialize the strategy with configuration and market data.

        Args:
            logger (Logger): Logger instance for logging messages.
            data (DataFrame): Historical market data (e.g., OHLCV).
            config (dict): Configuration dictionary with indicators and other parameters.
        """
        self.logger = logger
        self.data = data
        self.config = config
        self.indicators = {}
        
        for name, settings in self.config["indicators"].items():
            if settings["turn_on"]:
                self.logger.log(f"Initializing indicator: {name}", "INFO")
                
                args = settings["args"]
                args["logger"] = self.logger
                args["signal_conditions"] = settings["signal_conditions"]
                
                file_name = settings["file_name"]
                class_name = settings["class_name"]
                
                self.indicators[name] = IndicatorFactory(self.logger).create_indicator(
                    file_name,
                    class_name,
                    **args
                )
            
    def add_indicator(self):
        """
        Adds an indicator to the strategy.

        Args:
            indicator: Initialized indicator object.
            name: Name of the indicator.
            signal_conditions: Buy/sell signal conditions for the indicator.
        """
        if not self.indicators:
            self.logger.log("No indicators initialized, exiting...", "ERROR")
            return False
        
        return True

    def calculate_indicators(self):
        """
        Calculate all initialized indicators.
        """
        
        for name, indicator_class in self.indicators.items():
            self.logger.log(f"Calculating {name}...", "INFO")
            self.data = indicator_class.calculate(self.data)
            self.logger.log(f"Columns after {name} calculation: {self.data.columns}", "DEBUG")

    def get_signals(self):
        """
        Fetch signals from all indicators.

        Returns:
            DataFrame: A DataFrame with indicator signals added as columns.
        """
        for name, indicator_class in self.indicators.items():
            self.logger.log(f"Fetching signals for {name}...", "INFO")
            self.data[f"{name}_signal"] = indicator_class.get_signals(self.data)
        self.data['signal'] = self.data[['macd_signal', 'stochrsi_signal']].apply(
        lambda row: 1 if 1 in row.values else -1 if -1 in row.values else 0, axis=1
        )
        return self.data

    def execute_strategy(self):
        """
        Executes the strategy based on indicator signals.

        Example:
            Combine multiple indicator signals to generate a buy/sell decision.
        """
        self.calculate_indicators()
        signals = self.get_signals()

        for i in range(len(self.data)):
            buy_signals = sum(1 for name in signals if signals[name][i] == "buy")
            sell_signals = sum(1 for name in signals if signals[name][i] == "sell")

            if buy_signals > sell_signals:
                self.logger.log(f"Buy signal at index {i}", "INFO")
            elif sell_signals > buy_signals:
                self.logger.log(f"Sell signal at index {i}", "INFO")
            else:
                self.logger.log(f"No trade signal at index {i}", "INFO")
