import yfinance as yf
import pandas as pd
from sqlalchemy.orm import Session
from app.models.symbol import Symbol
from app.models.price import Price
from datetime import datetime

def fetch_and_store_price_data(db: Session, ticker: str, start_date: str, end_date: str):
    """
    Busca dados históricos de um ticker no Yahoo Finance e os armazena no banco de dados.
    """
    print(f"Buscando dados para o ticker: {ticker}...")


    try:
        data = yf.download(ticker, start=start_date, end=end_date)
        if data.empty:
            print(f"Nenhum dado encontrado para {ticker} no período especificado.")
            return {"message": f"Nenhum dado encontrado para {ticker}"}
    except Exception as e:
        print(f"Erro ao buscar dados do yfinance: {e}")
        return {"error": str(e)}

    symbol = db.query(Symbol).filter(Symbol.ticker == ticker).first()
    if not symbol:
        print(f"Ticker {ticker} não encontrado no banco. Criando novo registro...")
        try:
            ticker_info = yf.Ticker(ticker).info
            symbol = Symbol(
                ticker=ticker,
                name=ticker_info.get('longName', 'N/A'),
                exchange=ticker_info.get('exchange', 'N/A'),
                currency=ticker_info.get('currency', 'N/A')
            )
        except Exception:
             symbol = Symbol(ticker=ticker, name=ticker)

        db.add(symbol)
        db.commit()
        db.refresh(symbol)
        print(f"Ticker {ticker} criado com ID: {symbol.id}")


    print(f"Inserindo {len(data)} registros de preços para {ticker}...")
    
    prices_to_insert = []
    for index, row in data.iterrows():
        price_entry = Price(
            symbol_id=symbol.id,
            date=index.date(),
            open=float(row['Open']),
            high=float(row['High']),
            low=float(row['Low']),
            close=float(row['Close']),
            volume=int(row['Volume'])
        )
        prices_to_insert.append(price_entry)

    db.add_all(prices_to_insert)
    db.commit()

    print("Dados inseridos com sucesso!")
    return {"message": f"{len(data)} registros para {ticker} inseridos com sucesso."}