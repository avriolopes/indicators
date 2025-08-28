from abc import ABC, abstractmethod

class IndicatorInterface(ABC):
    @abstractmethod
    def __init__(self, config):
        """Initialize the indicator with its specific configuration."""
        pass

    @abstractmethod
    def calculate(self, data):
        """Calculate the indicator based on input data."""
        pass

    @abstractmethod
    def get_signals(self):
        """Return the buy/sell signals based on the indicator."""
        pass
