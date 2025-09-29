from app.core.database import SessionLocal
from app.models.symbol import Symbol

def seed_tickers():
    """
    Adiciona alguns tickers iniciais ao banco de dados se eles não existirem.
    """
    db = SessionLocal()
    try:
        tickers_to_seed = [
            {"ticker": "PETR4.SA", "name": "Petrobras", "exchange": "SAO"},
            {"ticker": "VALE3.SA", "name": "Vale", "exchange": "SAO"},
            {"ticker": "ITUB4.SA", "name": "Itaú Unibanco", "exchange": "SAO"},
            {"ticker": "BBDC4.SA", "name": "Bradesco", "exchange": "SAO"},
            {"ticker": "AAPL", "name": "Apple Inc.", "exchange": "NMS"},
        ]

        existing_tickers = {s.ticker for s in db.query(Symbol).all()}

        for ticker_data in tickers_to_seed:
            if ticker_data["ticker"] not in existing_tickers:
                symbol = Symbol(**ticker_data)
                db.add(symbol)
                print(f"Adicionando ticker: {ticker_data['ticker']}")
        
        db.commit()
        print("Seed concluído com sucesso.")

    finally:
        db.close()

if __name__ == "__main__":
    seed_tickers()