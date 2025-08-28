from backtesting.backtest_result import BacktestResult
from utils.logger import Logger

class PerformanceMetrics:
    def __init__(self, logger: Logger):
        self.logger = logger

    def evaluate(self, result: BacktestResult):
        total_profit = result.get_total_profit()
        win_rate = result.get_win_rate()
        max_drawdown = result.get_max_drawdown()

        self.logger.log(f"Total Profit: ${total_profit:.2f}", "INFO")
        self.logger.log(f"Win Rate: {win_rate:.2f}%", "INFO")
        self.logger.log(f"Max Drawdown: ${max_drawdown:.2f}", "INFO")
