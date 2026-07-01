"""SMA moving-average crossover: long when fast SMA crosses above slow, flat when
it crosses back below. The Phase 0 end-to-end reference strategy (M1)."""

import backtrader as bt


class SmaCrossover(bt.Strategy):
    params = dict(fast=20, slow=50)

    def __init__(self):
        fast = bt.indicators.SMA(self.data.close, period=self.p.fast)
        slow = bt.indicators.SMA(self.data.close, period=self.p.slow)
        self.crossover = bt.indicators.CrossOver(fast, slow)

    def next(self):
        if not self.position:
            if self.crossover > 0:
                self.buy()
        elif self.crossover < 0:
            self.close()
