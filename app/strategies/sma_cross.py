import backtrader as bt
import math

class SmaCrossStrategy(bt.Strategy):
    params = (
        ('fast_length', 50),
        ('slow_length', 200),
        ('risk_percentage', 1.0), 
    )

    def __init__(self):
        self.dataclose = self.datas[0].close
        self.order = None

        self.sma_fast = bt.indicators.SimpleMovingAverage(
            self.datas[0], period=self.params.fast_length
        )
        self.sma_slow = bt.indicators.SimpleMovingAverage(
            self.datas[0], period=self.params.slow_length
        )

        self.atr = bt.indicators.AverageTrueRange(self.datas[0], period=14)

    def log(self, txt, dt=None):
        dt = dt or self.datas[0].datetime.date(0)
        print(f'{dt.isoformat()}, {txt}')

    def notify_order(self, order):
        if order.status in [order.Submitted, order.Accepted]:
            return 

        if order.status in [order.Completed]:
            if order.isbuy():
                self.log(f"COMPRA EXECUTADA, Preço: {order.executed.price:.2f}, Custo: {order.executed.value:.2f}, Comissão: {order.executed.comm:.2f}")
            elif order.issell():
                self.log(f"VENDA EXECUTADA, Preço: {order.executed.price:.2f}, Custo: {order.executed.value:.2f}, Comissão: {order.executed.comm:.2f}")
            
            self.bar_executed = len(self)

        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log('Ordem Cancelada/Margem/Rejeitada')

        self.order = None

    def next(self):
        if self.order:
            return 
        
        if self.position:
            if self.sma_fast[0] < self.sma_slow[0]:
                self.log('SINAL DE VENDA (cruzamento), Fechando posição')
                self.close()


        else:
            if self.sma_fast[0] > self.sma_slow[0]:
   
                stop_price = self.dataclose[0] - (self.atr[0] * 2)


                risco_por_acao = self.dataclose[0] - stop_price
                if risco_por_acao <= 0:
                    return 
                
                capital_a_arriscar = (self.params.risk_percentage / 100) * self.broker.getvalue()
                
                size_to_buy = math.floor(capital_a_arriscar / risco_por_acao)

                if size_to_buy <= 0:
                    self.log(f"Cálculo de tamanho de posição resultou em {size_to_buy}, abortando compra.")
                    return

                self.log(f'SINAL DE COMPRA, Preço: {self.dataclose[0]:.2f}, Stop: {stop_price:.2f}, Size: {size_to_buy}')

              
                self.buy(size=size_to_buy)
            