from typing import List, Dict

class BacktestResult:
    def __init__(self, initial_capital: float, final_capital: float, trades: List[Dict[str, float]]):
        self.initial_capital = initial_capital
        self.final_capital = final_capital
        self.trades = trades

    def get_total_profit(self) -> float:
        return self.final_capital - self.initial_capital

    def get_win_rate(self) -> float:
        wins = [trade for trade in self.trades if trade['profit'] > 0]
        return (len(wins) / len(self.trades)) * 100 if self.trades else 0.0

    def get_max_drawdown(self) -> float:
        peak = self.initial_capital
        max_dd = 0.0
        for trade in self.trades:
            current = self.initial_capital + sum(t['profit'] for t in self.trades[:self.trades.index(trade)+1])
            if current > peak:
                peak = current
            drawdown = peak - current
            if drawdown > max_dd:
                max_dd = drawdown
        return max_dd
