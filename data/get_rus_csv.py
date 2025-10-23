import requests
import apimoex
import pandas as pd
import os


def get_ticket_csv(tiker: str):
    ticket = tiker.upper()
    with requests.Session() as session:
        data = apimoex.get_board_history(session, f'{ticket}')
        df = pd.DataFrame(data)
        
        # Выводим названия столбцов, чтобы проверить их
        print(df.columns)
        
        df.fillna(0, inplace=True)
        
        # Устанавливаем индекс 'TRADEDATE'
        df.set_index('TRADEDATE', inplace=True)
        df.drop(['BOARDID', 'VALUE'], axis=1, inplace=True)
        
        if os.path.exists(f'{ticket}.csv'):
            os.remove(f'{ticket}.csv')
        
        df.to_csv(f'{ticket}.csv')
