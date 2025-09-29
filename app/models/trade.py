from sqlalchemy import Column, Integer, Float, Date, String, ForeignKey
from app.core.database import Base

class Trade(Base):
    __tablename__ = "trades"
    id = Column(Integer, primary_key=True, index=True)
    backtest_id = Column(Integer, ForeignKey("backtests.id"), nullable=False)
    date = Column(Date, nullable=False)
    side = Column(String, nullable=False) # 'BUY' or 'SELL'
    price = Column(Float, nullable=False)
    size = Column(Float, nullable=False)
    commission = Column(Float, nullable=False)
    pnl = Column(Float, nullable=False)