import geopandas as gpd
import pandas as pd
import numpy as np
from mgwr.gwr import GWR
from mgwr.sel_bw import Sel_BW
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.linear_model import LinearRegression

# 读取数据
data = pd.read_csv('path_to_your_data.csv')

# 转换为 GeoDataFrame
geometry = gpd.points_from_xy(data['LONGITUDE'], data['LATITUDE'])
gdf = gpd.GeoDataFrame(data, geometry=geometry)

# 提取所需列
X = gdf[['MEAN_TEMP', 'CUMULATIVE_PRCP', 'MEAN_WDSP']].values
y = gdf['MEAN_NDVI'].values
coords = gdf[['longitude', 'latitude']].values
time = gdf['time'].values

# 选择最优带宽
selector = Sel_BW(coords, y, X)
bw = selector.search()
print(f'Optimal bandwidth: {bw}')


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