import importlib
from utils.logger import Logger

class IndicatorFactory:
    def __init__(self, logger: Logger):
        """
        Initializes the IndicatorFactory.

        :param logger: Logger instance for logging messages.
        """
        self.logger = logger

    def dynamic_import(self, file_name, class_name):
        """
        Dynamically imports a class from a module.
        :param module_name: The name of the module (file name without `.py`).
        :param class_name: The name of the class to import.
        :return: The class object.
        """
        module_name = "indicators." + file_name
        module = importlib.import_module(module_name)
        return getattr(module, class_name)

    def create_indicator(self, file_name, class_name, **kwargs):
        
        """
        Factory method to create indicator instances based on the indicator name.
        """
        self.logger.log(f"Creating indicator: {class_name}", "INFO")

        IndicatorClass = self.dynamic_import(file_name, class_name)
        return IndicatorClass(**kwargs)

        # indicator_name = indicator_name.lower()
        # if indicator_name == 'macd':
        #     return MACDIndicator(
        #         logger = self.logger,
        #         fast_period = args.get('fast_period', 12),
        #         slow_period = args.get('slow_period', 26),
        #         signal_period = args.get('signal_period', 9),
        #         signal_conditions = signal_conditions
        #     )
        # elif indicator_name == 'stochrsi':
        #     return StochRSIIndicator(
        #         logger = self.logger,
        #         window = args.get('window', 14),
        #         smooth1 = args.get('smooth1', 3),
        #         smooth2 = args.get('smooth2', 3),
        #         signal_conditions = signal_conditions
        #     )
        # else:
        #     self.logger.log(f"Indicator '{indicator_name}' is not supported.", "ERROR")
        #     raise ValueError(f"Indicator '{indicator_name}' is not supported.")
