"""MACD crossover: long when the MACD line crosses above its signal line, flat
when it crosses back below."""

import backtrader as bt


class MacdCross(bt.Strategy):
    params = dict(fast=12, slow=26, signal=9)

    def __init__(self):
        macd = bt.indicators.MACD(
            self.data.close,
            period_me1=self.p.fast,
            period_me2=self.p.slow,
            period_signal=self.p.signal,
        )
        self.crossover = bt.indicators.CrossOver(macd.macd, macd.signal)

    def next(self):
        if not self.position:
            if self.crossover[0] > 0:
                self.buy()
        elif self.crossover[0] < 0:
            self.close()
