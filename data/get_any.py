import yfinance as yf
import pandas as pd

def get_any(ticker: str):
    # Получаем исторические данные с помощью yfinance с дневным интервалом
    if ticker.endswith("USDT") or ticker.endswith("USDC"):
        data = yf.download(ticker[:-4]+"-"+ticker[-4:-1], period="max", interval="1d")
    else:
        data = yf.download(ticker, period="max", interval="1d")
    data = pd.DataFrame(data)
    
    # Проверяем, что данные не пустые
    if data.empty:
        print("Нет данных для указанного тикера.")
        return
    
    # Добавляем индекс как 'TRADEDATE' и переименовываем столбцы
    data.reset_index(inplace=True)
    data.rename(columns={'Date': 'TRADEDATE', 'Close': 'CLOSE', 'Volume': 'VOLUME'}, inplace=True)
    
    # Оставляем только нужные столбцы
    data = data[['TRADEDATE', 'CLOSE', 'VOLUME']]
    
    # Сохраняем данные в CSV
    csv_path = f'{ticker.upper()}.csv'
    data.to_csv(csv_path, index=False)
    print(f"Данные сохранены в {csv_path}")
