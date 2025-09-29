from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, timedelta
import time

from app.core.database import SessionLocal
from app.models.symbol import Symbol
from app.models.price import Price
from app.services.data_fetcher import fetch_and_store_price_data

def update_all_tickers():
    """
    Busca a lista de todos os tickers no banco e atualiza os dados de preço para cada um.
    """
    db = SessionLocal()
    try:
        tickers = db.query(Symbol).all()
        if not tickers:
            print("Nenhum ticker cadastrado no banco. Nada a fazer.")
            return

        print(f"Iniciando atualização de dados para {len(tickers)} ticker(s)...")

        for symbol in tickers:
           
            last_price_date = db.query(func.max(Price.date)).filter(Price.symbol_id == symbol.id).scalar()

            start_date_to_fetch = date(2020, 1, 1) 
            if last_price_date:
                start_date_to_fetch = last_price_date + timedelta(days=1)
            
            today = date.today()

            if start_date_to_fetch >= today:
                print(f"Os dados para {symbol.ticker} já estão atualizados. Pulando.")
                continue
            
            print(f"Atualizando {symbol.ticker} de {start_date_to_fetch.strftime('%Y-%m-%d')} até {today.strftime('%Y-%m-%d')}")
            
    
            fetch_and_store_price_data(
                db, 
                ticker=symbol.ticker, 
                start_date=start_date_to_fetch.strftime('%Y-%m-%d'), 
                end_date=today.strftime('%Y-%m-%d')
            )
            
            time.sleep(1) 

        print("Atualização de dados concluída.")

    finally:
        db.close()

if __name__ == "__main__":
    update_all_tickers()