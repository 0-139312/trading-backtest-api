from sqlalchemy import Column, Integer, String, Float, Date, DateTime
from sqlalchemy.sql import func
from app.core.database import Base

class Backtest(Base):
    __tablename__ = "backtests"
        
    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    ticker = Column(String, nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    strategy_type = Column(String, nullable=False)
    strategy_params_json = Column(String) # Usaremos String para armazenar JSON por simplicidade
    initial_cash = Column(Float, nullable=False)
    commission = Column(Float, nullable=False)
    status = Column(String, default="PENDING")