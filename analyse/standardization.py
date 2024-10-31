# 建立不同气象因子的多元回归，获取不同因子的标准化回归系数

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression

# 读取 Excel 文件
file_path = r'D:\pyCharm\project\files\phenomena\temperature_data.xlsx'
df = pd.read_excel(file_path)

# 显示原始数据
print("Original Data:")
print(df.head())

# 选择参与回归的自变量
X = df[['temperature', 'precipitation']]

# 计算每个自变量的平均值和标准差
means = X.mean()
stds = X.std()

# 标准化自变量数据
X_standardized = (X - means) / stds

# 显示标准化后的自变量数据
print("\nStandardized Data for Regressors:")
print(X_standardized.head())

# 假设因变量是 'ndvi'
y = df['ndvi']

# 创建线性回归模型
model = LinearRegression()

# 拟合模型
model.fit(X_standardized, y)

# 获取标准化回归系数
standardized_coefficients = model.coef_

# 打印标准化回归系数
print("\nStandardized Coefficients:")
for var, coef in zip(X.columns, standardized_coefficients):
    print(f"{var}: {coef}")

# 创建一个新的 DataFrame 来存储参与回归的数据
result_df = X.copy()
result_df['ndvi'] = y

# 添加标准化回归系数
coefficients_df = pd.DataFrame({
    'Variable': X.columns,
    'Standardized Coefficient': standardized_coefficients
})

# 保存结果到新的 Excel 文件
output_file_path = 'standardized_data_and_coefficients.xlsx'
with pd.ExcelWriter(output_file_path) as writer:
    result_df.to_excel(writer, sheet_name='Data for Regression', index=False)
    coefficients_df.to_excel(writer, sheet_name='Coefficients', index=False)

print(f"\nResults saved to '{output_file_path}'")