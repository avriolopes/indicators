from data.data_loader import DataLoader
from strategy.strategy import Strategy
from utils.logger import Logger
from configs.config_manager import ConfigManager
from backtesting.backtester import Backtester
from backtesting.performance_metrics import PerformanceMetrics

def main():
    logger = Logger()
    
    config_manager = ConfigManager(
        config_path = 'configs/config.json',
        logger = logger
    )
    
    data_loader = DataLoader(logger)
    data = data_loader.load_data('1h')
        
    strategy = Strategy(logger, data, config_manager.config)
    
    if strategy.add_indicator():

        strategy.calculate_indicators()
        strategy_data = strategy.get_signals()

        backtester = Backtester(logger)
        backtest_result = backtester.run_backtest(strategy_data)
        
        performance = PerformanceMetrics(logger)
        performance.evaluate(backtest_result)
        
        strategy_data.to_csv('results/indicators_signals_data.csv')

if __name__ == "__main__":
    main()
