import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.database import Base
from app.services.data_fetcher import fetch_and_store_price_data
from app.models.symbol import Symbol
from app.models.price import Price


SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


Base.metadata.create_all(bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """Cria uma nova sessão de banco de dados para cada teste."""
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session  
    
    session.close()
    transaction.rollback() 
    connection.close()


def test_fetch_new_symbol(db_session):
    """
    Testa se a função busca dados e cria um novo símbolo e preços corretamente.
    """
    ticker = "ITUB4.SA" 
    start_date = "2023-01-01"
    end_date = "2023-01-10"

    result = fetch_and_store_price_data(db_session, ticker, start_date, end_date)

    assert "inseridos com sucesso" in result["message"]


    symbol = db_session.query(Symbol).filter(Symbol.ticker == ticker).first()
    assert symbol is not None
    assert symbol.ticker == ticker


    price_count = db_session.query(Price).filter(Price.symbol_id == symbol.id).count()
    assert price_count > 0