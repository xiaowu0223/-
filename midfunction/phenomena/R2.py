import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
import matplotlib.pyplot as plt
'''
计算单个因子的相关系数R^2,相关系数最高的作为时滞
'''
# 读取数据
data = pd.read_csv(r'D:\pyCharm\project\files\phenomena\test.csv')

# 提取自变量和因变量
X_columns = ['MEAN_TEMP', 'MAX_TEMP', 'MIN_TEMP', 'CUMULATIVE_PRCP', 'MEAN_WDSP', 'MEAN_DEWP', 'MEAN_STP', 'MEAN_VISIB',
             'MAX_MXSPD']
y = data['MEAN_NDVI'].values

# 存储结果
results = []

# 循环遍历每个自变量
for column in X_columns:
    X = data[[column]].values  # 当前自变量
    model = LinearRegression()
    model.fit(X, y)

    # 预测
    y_pred = model.predict(X)

    # 计算 R^2 值
    r2 = r2_score(y, y_pred)
    results.append((column, r2))

    # # 可视化结果
    # plt.figure(figsize=(10, 5))
    # plt.scatter(X, y, color='blue', label='Actual Data')
    # plt.plot(X, y_pred, color='red', label='Predicted Line')
    # plt.xlabel(column)
    # plt.ylabel('MEAN_NDVI')
    # plt.title(f'Linear Regression Model for {column}')
    # plt.legend()
    # plt.show()

# 打印每个自变量的 R^2 值
print("R^2 values for each variable:")
for column, r2 in results:
    print(f"{column}: R^2 = {r2:.4f}")

# 将结果保存到 CSV 文件
results_df = pd.DataFrame(results, columns=['Variable', 'R2'])
results_file_path = r'D:\pyCharm\project\files\phenomena\r2_results.csv'
results_df.to_csv(results_file_path, index=False)
print(f"Results saved to '{results_file_path}'")