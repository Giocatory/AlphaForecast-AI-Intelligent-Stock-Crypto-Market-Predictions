import pandas as pd
from autots import AutoTS
import os


def predict_with_autots(ticket_path: str):
    # Загружаем данные
    df = pd.read_csv(ticket_path)

    # Преобразуем столбец 'TRADEDATE' в формат datetime
    df['TRADEDATE'] = pd.to_datetime(df['TRADEDATE'], errors='coerce')
    
    # Убираем строки с пропущенными значениями
    df = df[['TRADEDATE', 'CLOSE']].dropna()

    # Убедимся, что столбец 'TRADEDATE' успешно преобразован
    if not pd.api.types.is_datetime64_any_dtype(df['TRADEDATE']):
        raise ValueError("TRADEDATE не удалось преобразовать в datetime")

    # Инициализация модели AutoTS
    model = AutoTS(forecast_length=2, frequency='infer', ensemble='simple')

    # Тренировка модели на данных
    model = model.fit(df, date_col='TRADEDATE', value_col='CLOSE')

    # Получаем предсказания
    prediction = model.predict()
    forecast = prediction.forecast

    # Выводим предсказанные цены
    print(f"\n\nПрогноз на следующие два дня:\n{forecast}")
    
    return forecast
