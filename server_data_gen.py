import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from datetime import datetime, timedelta

# Подключение (замени password на пароль друга!)
engine = create_engine('postgresql://postgres:password@localhost:5432/server_monitoring')

# Генерируем данные за 24 часа (1440 минут)
now = datetime.now()
rows = []
for i in range(1440):
    time = now - timedelta(minutes=i)
    # Симулируем нагрузку: база 30% + синусоида + случайные всплески
    cpu = 30 + 20 * np.sin(i / 60) + np.random.normal(0, 5)
    ram = 40 + 10 * np.sin(i / 100) + np.random.normal(0, 2)
    net = 50 + np.random.normal(0, 15)
    rows.append([time, abs(cpu), abs(ram), abs(net)])

df = pd.DataFrame(rows, columns=['timestamp', 'cpu_usage', 'ram_usage', 'network_traffic'])
df.to_sql('server_metrics', engine, if_exists='replace', index=False)
print("Данные успешно созданы и сохранены в базу!")




from prophet import Prophet

# Берем данные из базы
df_db = pd.read_sql("SELECT timestamp as ds, cpu_usage as y FROM server_metrics", engine)

# Обучаем модель Prophet
model = Prophet()
model.fit(df_db)

# Просим предсказать следующие 15 минут
future = model.make_future_dataframe(periods=15, freq='min')
forecast = model.predict(future)

# Посмотрим на результат
print(forecast[['ds', 'yhat']].tail(15))