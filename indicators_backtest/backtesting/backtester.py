import pandas as pd
from backtesting.backtest_result import BacktestResult
from utils.logger import Logger
from datetime import datetime

class Backtester:
    def __init__(self, logger: Logger):
        self.logger = logger

    def run_backtest(
        self,
        data: pd.DataFrame,
        output_csv_path: str = "results/backtest_trade_records.csv"
    ) -> BacktestResult:
        """
        Runs the backtest with alternating long and short positions and saves trade records to a CSV file.

        :param data: DataFrame with trading signals and close prices.
        :param output_csv_path: Path to save the trade records as CSV.
        :return: BacktestResult containing the results of the backtest.
        """
        self.logger.log("Starting backtest", "INFO")
        try:
            if 'signal' not in data.columns or 'close' not in data.columns:
                raise KeyError("The data DataFrame must contain 'signal' and 'close' columns.")

            initial_capital = 10000
            capital = initial_capital
            position = 0
            trades = []
            trade_records = []

            for index, row in data.iterrows():
                signal = row['signal']
                close_price = row['close']
                if signal == 1:
                    if position == -1:
                        exit_time = index
                        exit_price = close_price
                        profit = (entry_price - exit_price) / entry_price * 100
                        pnl_value = capital * (profit / 100)
                        initial_balance = capital
                        capital += pnl_value
                        trades.append({
                            'entry_time': entry_time,
                            'exit_time': exit_time,
                            'profit': profit
                        })
                        trade_records.append({
                            'Entry Time': datetime.fromtimestamp(float(entry_time) / 1000).strftime('%Y-%m-%d %H:%M:%S'),
                            'Entry Price': entry_price,
                            'Signal Type': 'Sell',
                            'Exit Time': datetime.fromtimestamp(float(exit_time) / 1000).strftime('%Y-%m-%d %H:%M:%S'),
                            'Exit Price': exit_price,
                            'PNL%': profit,
                            'Initial Balance': initial_balance,
                            'PNL Value': pnl_value,
                            'Current Balance': capital
                        })
                        # self.logger.log(
                        #     f"Close Short at {exit_price} on {exit_time} | Profit: {profit:.2f}%, PNL Value: {pnl_value:.2f}",
                        #     "INFO"
                        # )

                    position = 1
                    entry_time = index
                    entry_price = close_price
                    # self.logger.log(f"Open Long at {entry_price} on {entry_time}", "INFO")

                elif signal == -1:
                    if position == 1:
                        exit_time = index
                        exit_price = close_price
                        profit = (exit_price - entry_price) / entry_price * 100
                        pnl_value = capital * (profit / 100)
                        initial_balance = capital
                        capital += pnl_value
                        trades.append({
                            'entry_time': entry_time,
                            'exit_time': exit_time,
                            'profit': profit
                        })
                        trade_records.append({
                            'Entry Time': datetime.fromtimestamp(float(entry_time) / 1000).strftime('%Y-%m-%d %H:%M:%S'),
                            'Entry Price': entry_price,
                            'Signal Type': 'Buy',
                            'Exit Time': datetime.fromtimestamp(float(exit_time) / 1000).strftime('%Y-%m-%d %H:%M:%S'),
                            'Exit Price': exit_price,
                            'PNL%': profit,
                            'Initial Balance': initial_balance,
                            'PNL Value': pnl_value,
                            'Current Balance': capital
                        })
                        # self.logger.log(
                        #     f"Close Long at {exit_price} on {exit_time} | Profit: {profit:.2f}%, PNL Value: {pnl_value:.2f}",
                        #     "INFO"
                        # )

                    position = -1
                    entry_time = index
                    entry_price = close_price
                    # self.logger.log(f"Open Short at {entry_price} on {entry_time}", "INFO")

            if position != 0:
                exit_time = data.index[-1]
                exit_price = data.iloc[-1]['close']
                profit = (exit_price - entry_price) / entry_price * 100 if position == 1 else (entry_price - exit_price) / entry_price * 100
                pnl_value = capital * (profit / 100)
                initial_balance = capital
                capital += pnl_value
                signal_type = 'Buy' if position == 1 else 'Sell'
                trades.append({
                    'entry_time': entry_time,
                    'exit_time': exit_time,
                    'profit': profit
                })
                trade_records.append({
                    'Entry Time': datetime.fromtimestamp(float(entry_time) / 1000).strftime('%Y-%m-%d %H:%M:%S'),
                    'Entry Price': entry_price,
                    'Signal Type': signal_type,
                    'Exit Time': datetime.fromtimestamp(float(exit_time) / 1000).strftime('%Y-%m-%d %H:%M:%S'),
                    'Exit Price': exit_price,
                    'PNL%': profit,
                    'Initial Balance': initial_balance,
                    'PNL Value': pnl_value,
                    'Current Balance': capital
                })
                # self.logger.log(
                #     f"Final Close {signal_type} at {exit_price} on {exit_time} | Profit: {profit:.2f}%, PNL Value: {pnl_value:.2f}",
                #     "INFO"
                # )
            trade_records_df = pd.DataFrame(trade_records)
            trade_records_df.to_csv(output_csv_path, index=False)

            self.logger.log("Backtest completed and trade records saved to CSV", "INFO")
            return BacktestResult(
                initial_capital=initial_capital,
                final_capital=capital,
                trades=trades
            )
        except Exception as e:
            self.logger.log(f"Error during backtest: {e}", "ERROR")
            raise
