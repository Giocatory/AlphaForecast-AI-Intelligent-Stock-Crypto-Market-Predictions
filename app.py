import streamlit as st
from scripts.ask_to_pay import get_analysis
from scripts.with_autots import predict_with_autots
from data.get_rus_csv import get_ticket_csv
from data.get_any import get_any
import streamlit.components.v1 as components
import os
import shutil
import asyncio
import bcrypt
import aiosqlite

# Инициализируем состояние сессии
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False

# Функция инициализации базы данных с хешированным паролем
async def init_db():
    async with aiosqlite.connect("users.db") as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password TEXT
            )
        """)
        cursor = await db.execute("SELECT * FROM users WHERE username = ?", ("giocatory",))
        user = await cursor.fetchone()
        
        if not user:
            hashed_password = bcrypt.hashpw("IPsequence*351".encode(), bcrypt.gensalt()).decode()
            await db.execute("INSERT INTO users (username, password) VALUES (?, ?)", ("giocatory", hashed_password))
            await db.commit()

# Запускаем инициализацию базы данных
asyncio.run(init_db())

# Функция для проверки логина и пароля
async def check_credentials(username, password):
    async with aiosqlite.connect("users.db") as db:
        cursor = await db.execute("SELECT password FROM users WHERE username = ?", (username,))
        row = await cursor.fetchone()
        if row and bcrypt.checkpw(password.encode(), row[0].encode()):
            return True
    return False

# Авторизация
if not st.session_state["authenticated"]:
    st.title("Авторизация")
    username = st.text_input("Логин")
    password = st.text_input("Пароль", type="password")
    
    if st.button("Войти"):
        # Проверка логина и пароля
        if asyncio.run(check_credentials(username, password)):
            st.session_state["authenticated"] = True
            st.success("Авторизация прошла успешно!")
            st.query_params.update({"auth": "true"})
        else:
            st.error("Неверный логин или пароль!")
else:
    # Заголовок приложения
    st.title("Анализ стоимости акций")

    # Панель слева для ввода данных
    st.sidebar.header("Параметры анализа")

    # Поле для ввода тикера
    ticker = st.sidebar.text_input("Введите тикер", "BTCUSDT")

    # Поле для выбора региона
    region = st.sidebar.selectbox(
        "Выберите рынок",
        options=["Россия", "Америка", "Криптовалюта"],
        index=2  # По умолчанию "Криптовалюта"
    )

    # Поле для выбора интервала
    interval = st.sidebar.selectbox(
        "Выберите интервал",
        options=["1m", "5m", "15m", "30m", "1h", "2h", "4h", "1d", "1W", "1M"],
        index=7  # По умолчанию "1d"
    )

    # Преобразование выбора региона в screener и exchange
    screener = "russia" if region == "Россия" else "america" if region == "Америка" else "crypto"
    exchange = "RUS" if region == "Россия" else "NASDAQ" if region == "Америка" else "BYBIT"

    if screener == "crypto":
        exchange = st.sidebar.selectbox(
            "Выберите обменник",
            options=["BYBIT", "BINANCE", "COINEX", "COINBASE"],
            index=0
        )

    if screener == "america":
        exchange = st.sidebar.selectbox(
            "Выберите обменник",
            options=["NASDAQ", "MIL", "NYSE", "BCS", "TURQUOISE", "FINRA", "SIX"],
            index=0
        )

    # Главные вкладки приложения
    tab1, tab2, tab3 = st.tabs(["Результаты анализа", "График", "Запуск нейросетей"])

    # Вкладка 1: Результаты анализа
    with tab1:
        if st.sidebar.button("Запустить анализ"):
            result = get_analysis(symbol=ticker, screener=screener, exchange=exchange, interval=interval)
            st.write("### Результаты анализа")
            st.write(result)
        else:
            st.write("Выберите параметры и нажмите 'Запустить анализ'")

    # Вкладка 2: График
    with tab2:
        st.write("### График Тикера")
        symbol = f"{exchange}:{ticker}"
        tradingview_widget = f"""
        <div class="tradingview-widget-container" style="height:500px; width:100%; margin: 0 auto;">
          <div class="tradingview-widget-container__widget" style="height:500px; width:100%"></div>
          <script type="text/javascript" src="https://s3.tradingview.com/external-embedding/embed-widget-advanced-chart.js" async>
          {{
            "width": "980",
            "height": "500",
            "autosize": true,
            "symbol": "{symbol}",
            "interval": "{interval.upper()}",
            "timezone": "Etc/UTC",
            "theme": "dark",
            "style": "1",
            "locale": "ru",
            "allow_symbol_change": true,
            "calendar": false
          }}
          </script>
        </div>
        """
        components.html(tradingview_widget, height=500, width=1000)

    # Вкладка 3: Запуск нейросетей
    with tab3:
        st.write("### Прогнозирование с использованием AutoTS")
        
        if st.button("Получить данные и запустить прогноз"):
            # Определяем путь для CSV файла
            csv_path = f"{ticker.upper()}.csv"
            
            # Анимация загрузки
            with st.spinner("Загружаем данные и создаем прогноз (это может занимать от 20 до 80 минут)..."):
                try:
                    # Загрузка данных в зависимости от региона
                    if screener == "russia":
                        get_ticket_csv(ticker)
                    else:
                        get_any(ticker)

                    # Проверка, что файл действительно создан и содержит нужные данные
                    if os.path.exists(csv_path):
                        # Запуск прогнозирования с AutoTS
                        forecast_autots = predict_with_autots(csv_path)
                        st.write("### Прогноз на следующие два дня:")
                        st.write(forecast_autots)
                    else:
                        st.error("Ошибка: не удалось получить данные для указанного тикера.")
                        
                except Exception as e:
                    st.error(f"Ошибка при получении данных или прогнозировании: {e}")
                
                # Удаление CSV после использования
                finally:
                    if os.path.exists(csv_path):
                        os.remove(csv_path)
                        shutil.rmtree('scripts/__pycache__', ignore_errors=True)
                        shutil.rmtree('data/__pycache__', ignore_errors=True)
