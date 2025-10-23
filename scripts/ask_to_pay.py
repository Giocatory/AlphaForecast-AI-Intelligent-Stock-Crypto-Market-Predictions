from tradingview_ta import TA_Handler, Interval, Exchange

def get_analysis(symbol, screener="crypto", exchange="Bybit", interval=Interval.INTERVAL_1_DAY):
    try:
        handler = TA_Handler(
            symbol=symbol,
            screener=screener,
            exchange=exchange,
            interval=interval
        )
        analysis = handler.get_analysis()
        return f"""
    Обменник: {analysis.exchange}\n
    Интервал: {analysis.interval}\n
    Объем продаж: {analysis.indicators['volume']}\n\n
    Покупать? \n
    Рекомендация: {analysis.summary['RECOMMENDATION']}\n
    Моделей "ЗА ПОКУПКУ": {analysis.summary['BUY']}\n
    Моделей "ЗА ПРОДАЖУ": {analysis.summary['SELL']}\n
    Моделей "НЕЙТРАЛЬНО": {analysis.summary['NEUTRAL']}\n
    Цена закрытия:{analysis.indicators['close']}\n
    Цена открытия:{analysis.indicators['open']}\n
    Цена минимума:{analysis.indicators['low']}\n
    Цена максимума:{analysis.indicators['high']}\n
    """
    except Exception as e:
        return {"error": str(e)}