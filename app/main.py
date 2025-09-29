
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.core.database import SessionLocal

from app.api import backtest_router

app = FastAPI(
    title="Trading Algorithm Backtest API",
    description="Uma API para executar backtests de estratégias de trading.",
    version="0.1.0"
)


app.include_router(backtest_router.router)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



@app.get("/health", tags=["Status"])
def health_check():
    """
    Verifica se o serviço está no ar.
    """
    return {"status": "ok"}


@app.get("/health/db", tags=["Status"])
def health_check_db(db: Session = Depends(get_db)):
    """
    Verifica a conexão com o banco de dados.
    """
    try:
        db.execute(text('SELECT 1'))
        return {"status": "ok", "database": "connected"}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Database connection error: {e}")