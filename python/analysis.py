import pandas as pd
import pymysql
import matplotlib.pyplot as plt
from statsmodels.tsa.stattools import adfuller
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf

# ==============================
# 1) الاتصال بقاعدة البيانات
# ==============================
connection = pymysql.connect(
    host="localhost",
    user="root",
    password="habiba",
    database="pits"
)

query = """
SELECT visit_date, COUNT(*) AS daily_cases
FROM visits
GROUP BY visit_date
ORDER BY visit_date;
"""

df = pd.read_sql(query, connection)
connection.close()

# ==============================
# 2) تجهيز البيانات
# ==============================
df['visit_date'] = pd.to_datetime(df['visit_date'])
df.set_index('visit_date', inplace=True)

# ==============================
# 3) اختبار ADF قبل differencing
# ==============================
result = adfuller(df['daily_cases'])
print("Before Differencing:")
print("ADF Statistic:", result[0])
print("p-value:", result[1])
print("-" * 40)

# ==============================
# 4) Differencing
# ==============================
df_diff = df['daily_cases'].diff().dropna()

result_diff = adfuller(df_diff)
print("After Differencing:")
print("ADF Statistic:", result_diff[0])
print("p-value:", result_diff[1])
print("-" * 40)

# ==============================
# 5) رسم السلسلة الأصلية
# ==============================
plt.figure(figsize=(12,5))
plt.plot(df.index, df['daily_cases'])
plt.title("Daily Clinic Cases - 2024")
plt.xlabel("Date")
plt.ylabel("Number of Cases")
plt.show()

# ==============================
# 6) رسم ACF و PACF معًا
# ==============================
fig, axes = plt.subplots(2, 1, figsize=(10,8))

plot_acf(df_diff, lags=30, ax=axes[0])
axes[0].set_title("ACF (After Differencing)")

plot_pacf(df_diff, lags=30, ax=axes[1])
axes[1].set_title("PACF (After Differencing)")

plt.tight_layout()
plt.show()

# ==============================
# 7) عرض أول 5 صفوف
# ==============================
print(df.head())
from statsmodels.tsa.arima.model import ARIMA

model = ARIMA(df['daily_cases'], order=(1,1,1))
model_fit = model.fit()

print(model_fit.summary())
model = ARIMA(df['daily_cases'], order=(0,1,1))
model_fit = model.fit()
print(model_fit.summary())
forecast = model_fit.get_forecast(steps=30)
forecast_mean = forecast.predicted_mean
conf_int = forecast.conf_int()

plt.figure(figsize=(12,5))
plt.plot(df.index, df['daily_cases'], label="Actual")
plt.plot(forecast_mean.index, forecast_mean, label="Forecast", color="red")
plt.fill_between(
    forecast_mean.index,
    conf_int.iloc[:, 0],
    conf_int.iloc[:, 1],
    color="pink",
    alpha=0.3
)
plt.legend()
plt.title("30-Day Forecast")
plt.show()
from sklearn.metrics import mean_absolute_error, mean_squared_error
import numpy as np

# تقسيم البيانات
train = df['daily_cases'][:-30]
test = df['daily_cases'][-30:]

# تدريب الموديل
model = ARIMA(train, order=(0,1,1))
model_fit = model.fit()

# توقع على test
forecast_test = model_fit.forecast(steps=30)

# حساب المقاييس
mae = mean_absolute_error(test, forecast_test)
rmse = np.sqrt(mean_squared_error(test, forecast_test))

print("MAE:", mae)
print("RMSE:", rmse)