"""RSI reversion: buy when RSI is oversold, exit when overbought."""

import backtrader as bt


class RsiReversion(bt.Strategy):
    params = dict(period=14, oversold=30, overbought=70)

    def __init__(self):
        self.rsi = bt.indicators.RSI(self.data.close, period=self.p.period, safediv=True)

    def next(self):
        if not self.position:
            if self.rsi[0] < self.p.oversold:
                self.buy()
        elif self.rsi[0] > self.p.overbought:
            self.close()
