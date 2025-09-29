# app/services/backtester.py

import backtrader as bt
import pandas as pd
from sqlalchemy.orm import Session

from app.strategies import SmaCrossStrategy
from app.models.symbol import Symbol
from app.models.backtest import Backtest as BacktestModel
from app.models.metric import Metric as MetricModel
from app.models.trade import Trade as TradeModel

# Adiciona um "analisador" customizado para extrair a lista de trades
class TradeList(bt.Analyzer):
    def get_analysis(self):
        return self.trades

    def __init__(self):
        self.trades = []

    def notify_trade(self, trade):
        if trade.isclosed:
            self.trades.append({
                'date': trade.dtclose.date() if isinstance(trade.dtclose, datetime) else trade.dtclose,
                'side': 'SELL' if trade.islong else 'BUY', # O lado que fechou a posição
                'price': trade.price,
                'size': trade.size,
                'pnl': trade.pnl,
                'commission': trade.commission
            })

def run_backtest_logic(db: Session, backtest_id: int):
    """
    Função principal que executa a lógica de um backtest específico.
    """
    backtest_run = db.query(BacktestModel).filter(BacktestModel.id == backtest_id).first()
    if not backtest_run:
        print(f"ERRO: Backtest com ID {backtest_id} não encontrado.")
        return

    print(f"Iniciando execução do backtest ID: {backtest_run.id} para o ticker {backtest_run.ticker}")
    backtest_run.status = "RUNNING"
    db.commit()

    try:
        symbol = db.query(Symbol).filter(Symbol.ticker == backtest_run.ticker).first()
        if not symbol:
            raise ValueError(f"Ticker {backtest_run.ticker} não encontrado no banco de dados.")

        query = (
            f"SELECT date, open, high, low, close, volume FROM prices "
            f"WHERE symbol_id = {symbol.id} "
            f"AND date BETWEEN '{backtest_run.start_date}' AND '{backtest_run.end_date}' "
            f"ORDER BY date ASC"
        )
        df = pd.read_sql(query, db.bind, index_col='date', parse_dates=['date'])

        if df.empty:
            raise ValueError("Não foram encontrados dados de preço para o período especificado.")

        cerebro = bt.Cerebro()

        if backtest_run.strategy_type == "sma_cross":
            cerebro.addstrategy(SmaCrossStrategy)
        else:
            raise ValueError(f"Estratégia '{backtest_run.strategy_type}' não suportada.")

        data_feed = bt.feeds.PandasData(dataname=df)
        cerebro.adddata(data_feed)
        cerebro.broker.setcash(backtest_run.initial_cash)
        cerebro.broker.setcommission(commission=backtest_run.commission)

        # --- NOVA PARTE: Analisadores para extrair resultados ---
        cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe_ratio')
        cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
        cerebro.addanalyzer(bt.analyzers.Returns, _name='returns')
        cerebro.addanalyzer(TradeList, _name='trade_list') # Nosso analisador customizado

        results = cerebro.run()
        strategy_instance = results[0]
        
        # --- NOVA PARTE: Extrai e salva as métricas ---
        analyzers = strategy_instance.analyzers
        sharpe_ratio = analyzers.sharpe_ratio.get_analysis().get('sharperatio', 0.0)
        max_drawdown = analyzers.drawdown.get_analysis().get('max', {}).get('drawdown', 0.0)
        total_return = analyzers.returns.get_analysis().get('rtot', 0.0)

        metric = MetricModel(
            backtest_id=backtest_id,
            total_return_pct=total_return * 100, # Converte para porcentagem
            sharpe_ratio=sharpe_ratio,
            max_drawdown_pct=max_drawdown
        )
        db.add(metric)
        
        # --- NOVA PARTE: Extrai e salva os trades ---
        trades = analyzers.trade_list.get_analysis()
        for t in trades:
            trade_entry = TradeModel(
                backtest_id=backtest_id,
                date=t['date'],
                side=t['side'],
                price=t['price'],
                size=t['size'],
                pnl=t['pnl'],
                commission=t['commission']
            )
            db.add(trade_entry)

        final_value = cerebro.broker.getvalue()
        print(f"Backtest Concluído. Valor Final: {final_value:.2f}")
        
        backtest_run.status = "COMPLETED"
        db.commit()

    except Exception as e:
        print(f"ERRO durante a execução do backtest {backtest_id}: {e}")
        backtest_run.status = "FAILED"
        db.commit()