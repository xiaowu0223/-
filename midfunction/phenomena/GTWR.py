from datetime import time

import geopandas as gpd
import pandas as pd
import numpy as np
from mgwr.gwr import GWR
from mgwr.sel_bw import Sel_BW
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.linear_model import LinearRegression
from dateutil.parser import parse
from calendar import monthrange

# 读取数据
data = pd.read_csv(r'D:\pyCharm\project\files\phenomena\1.csv')


# 定义一个函数来修正不合法的日期
def fix_date(date_str):
    try:
        return parse(date_str)
    except ValueError:
        year, month, day = map(int, date_str.split('-'))
        max_day = monthrange(year, month)[1]
        if day > max_day:
            day = max_day
        return parse(f'{year}-{month:02d}-{day:02d}')


# 分割日期范围并提取起始和结束日期
data[['start_date', 'end_date']] = data['DATE_RANGE'].str.split('_', expand=True)

# 修正并转换日期字符串为 datetime 对象
data['start_date'] = data['start_date'].apply(fix_date)
data['end_date'] = data['end_date'].apply(fix_date)

# 计算中间日期作为代表时间点
data['middle_date'] = data.apply(lambda row: row['start_date'] + ((row['end_date'] - row['start_date']) / 2), axis=1)

# 将中间日期转换为 Unix 时间戳
data['unix_time'] = data['middle_date'].apply(lambda x: int(x.timestamp()))

# 转换为 GeoDataFrame
geometry = gpd.points_from_xy(data['LONGITUDE'], data['LATITUDE'])
gdf = gpd.GeoDataFrame(data, geometry=geometry)

# 提取所需列
X = gdf[['MEAN_TEMP', 'CUMULATIVE_PRCP', 'MEAN_WDSP']].values
y = gdf['MEAN_NDVI'].values
coords = gdf[['LONGITUDE', 'LATITUDE']].values  # 注意这里应该是 LONGITUDE 和 LATITUDE

# 检查数据是否有缺失值
if np.isnan(X).any() or np.isnan(y).any() or np.isnan(coords).any():
    print("Data contains missing values. Please handle them.")
    exit(1)

# 检查数据维度
print(f"X shape: {X.shape}, type: {X.dtype}")
print(f"y shape: {y.shape}, type: {y.dtype}")
print(f"coords shape: {coords.shape}, type: {coords.dtype}")

# 选择最优带宽
selector = Sel_BW(coords, y, X)
bw = selector.search()
print(f'Optimal bandwidth: {bw}')


# 调试 GWR 模型
def debug_gwr(coords, y, X, bw):
    model = GWR(coords, y, X, bw)
    results = model.fit()
    print(f"Model coefficients: {results.params}")
    print(f"Model residuals: {results.resid_response}")

    # 检查 betas 和 self.X[i] 的形状
    for i in range(len(coords)):
        betas = results.params[i]
        x_i = X[i]
        print(f"i: {i}, x_i shape: {x_i.shape}, betas shape: {betas.shape}")
        predy = np.dot(x_i, betas)
        print(f"Predicted value: {predy}")

    return results


# 调用调试函数
results = debug_gwr(coords, y, X, bw)


# 自定义 GTWR 模型
def gtwr_predict(coords, time, y, X, bw, coords_test, time_test, X_test):
    n = len(coords)
    n_test = len(coords_test)
    predictions = np.zeros(n_test)

    for i in range(n_test):
        distances = np.sqrt(((coords - coords_test[i]) ** 2).sum(axis=1))
        time_diff = np.abs(time - time_test[i])
        weights = np.exp(- (distances ** 2 + time_diff ** 2) / bw ** 2)

        model = LinearRegression()
        model.fit(X, y, sample_weight=weights)
        predictions[i] = model.predict([X_test[i]])[0]

    return predictions


# 交叉验证
from sklearn.model_selection import KFold

kf = KFold(n_splits=5, shuffle=True, random_state=42)
mse = []

for train_index, test_index in kf.split(coords):
    coords_train, coords_test = coords[train_index], coords[test_index]
    y_train, y_test = y[train_index], y[test_index]
    X_train, X_test = X[train_index], X[test_index]
    time_train, time_test = time[train_index], time[test_index]

    # 预测
    y_pred = gtwr_predict(coords_train, time_train, y_train, X_train, bw, coords_test, time_test, X_test)
    mse.append(np.mean((y_test - y_pred) ** 2))

print(f'Mean Squared Error: {np.mean(mse)}')