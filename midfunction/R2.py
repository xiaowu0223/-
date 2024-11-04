import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
'''
单个因子相关系数R2计算，气象数据以10天为一单位处理后标准化；单个气象站点分别计算
'''
# 读取数据
data = pd.read_csv('data.csv')

# 提取自变量和因变量
X = data[['meteorological_data']].values  # 自变量
y = data['ndvi'].values  # 因变量

# 训练线性回归模型
model = LinearRegression()
model.fit(X, y)

# 预测
y_pred = model.predict(X)

# 计算 R^2 值
r2 = r2_score(y, y_pred)
print(f"R^2: {r2}")

# 可视化结果（可选）
import matplotlib.pyplot as plt

plt.scatter(X, y, color='blue', label='Actual Data')
plt.plot(X, y_pred, color='red', label='Predicted Line')
plt.xlabel('Meteorological Data')
plt.ylabel('NDVI')
plt.title('Linear Regression Model')
plt.legend()
plt.show()