"""Time-series momentum: long while N-day rate-of-change is above a threshold,
flat when it turns negative."""

import backtrader as bt


class Momentum(bt.Strategy):
    params = dict(period=90, threshold=0.0)

    def __init__(self):
        self.roc = bt.indicators.RateOfChange(self.data.close, period=self.p.period)

    def next(self):
        if not self.position:
            if self.roc[0] > self.p.threshold:
                self.buy()
        elif self.roc[0] < 0:
            self.close()
