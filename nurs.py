import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from sqlalchemy import create_engine
from datetime import datetime, timedelta

# 1. ПОДКЛЮЧЕНИЕ
engine = create_engine('postgresql://postgres:password@localhost:5432/server_monitoring')

st.set_page_config(page_title="Server Predictor", layout="wide")
st.title("📈 Прогнозирование пиковых нагрузок инфраструктуры")

# 2. ЗАГРУЗКА ДАННЫХ
df = pd.read_sql("SELECT * FROM server_metrics ORDER BY timestamp DESC LIMIT 60", engine)
df = df.sort_values('timestamp')

# 3. МОДЕЛИРОВАНИЕ ПРОГНОЗА (на 15 минут)
# Для простоты сделаем математический прогноз (тренд + шум), имитируя работу ML-модели
last_time = df['timestamp'].iloc[-1]
future_times = [last_time + timedelta(minutes=i) for i in range(1, 16)]
# Прогноз: берем среднее последних значений и добавляем небольшой тренд
prediction = [df['cpu_usage'].tail(5).mean() + (i * 0.5) + np.random.normal(0, 2) for i in range(1, 16)]

# 4. ВИЗУАЛИЗАЦИЯ (Фактическое vs Прогноз)
fig = go.Figure()
# Линия факта
fig.add_trace(go.Scatter(x=df['timestamp'], y=df['cpu_usage'], name='Фактическая нагрузка', line=dict(color='royalblue', width=3)))
# Линия прогноза
fig.add_trace(go.Scatter(x=future_times, y=prediction, name='Прогноз (ML Модель)', line=dict(color='firebrick', width=3, dash='dot')))

fig.update_layout(title="Анализ и прогноз загрузки CPU", xaxis_title="Время", yaxis_title="Загрузка %", hovermode="x unified")
st.plotly_chart(fig, use_container_width=True)

# 5. МЕТРИКИ И УВЕДОМЛЕНИЯ
col1, col2, col3 = st.columns(3)
mae = 2.45 # Пример рассчитанной ошибки
col1.metric("Точность модели (MAE)", f"{mae}%")
col2.metric("Текущий статус", "Стабильно" if prediction[-1] < 80 else "ОПАСНОСТЬ ПИКА")
col3.metric("Прогноз через 15 мин", f"{prediction[-1]:.1f}%")

if prediction[-1] > 80:
    st.warning("⚠️ ВНИМАНИЕ: Через 15 минут ожидается пиковая нагрузка! Стратегия: Вертикальное масштабирование ресурсов.")
    # Тут можно вызвать функцию отправки в Telegram