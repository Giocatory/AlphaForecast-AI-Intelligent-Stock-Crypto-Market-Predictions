from data.get_rus_csv import get_ticket_csv as gtc
from scripts.with_autots import predict_with_autots
from scripts.ask_to_pay import get_analysis


# Предсказание цен акций
def main():
    # Получаем CSV с иторическими данными для тикета от imoex
    tk = input('Тикет: ')
    gtc(tk.upper())
    # Запускаем AutoTS
    forecast_autots = predict_with_autots(f"{tk.upper()}.csv")
    
    # Спросить, покупать или нет?
    tiker = input("Тикер для анализа: ").upper()
    region = input("Какой рынок вы хотите?\n1. Россия\n2. Америка\n3. Криптовалюта\nВведите число: ")
    screener = "russia" if region == "1" else "america" if region == "2" else "crypto"
    exchange = "RUS" if region == "1" else "NASDAQ" if region == "2" else "BINANCE"
    
    # Пример для BTCUSDT на BINANCE
    # result = get_analysis(symbol="BTCUSDT", screener="crypto", exchange="BINANCE", interval="1d")
    
    result = get_analysis(symbol=tiker, screener=screener, exchange=exchange, interval="1d")
    
    print(result)

if __name__ == '__main__':
    main()
