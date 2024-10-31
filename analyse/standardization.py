import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression

# 读取 Excel 文件
file_path = r'D:\pyCharm\project\files\phenomena\temperature_data.xlsx'
df = pd.read_excel(file_path)

# 显示原始数据
print("Original Data:")
print(df.head())

# 计算每个变量的平均值和标准差
means = df.mean()
stds = df.std()

# 标准化数据
df_standardized = (df - means) / stds

# 显示标准化后的数据
print("\nStandardized Data:")
print(df_standardized.head())

# 假设因变量是 'ndvi'，自变量是 'latitude', 'longitude', 'temperature', 'precipitation'
y = df_standardized['ndvi']
X = df_standardized[['temperature', 'precipitation']]

# 创建线性回归模型
model = LinearRegression()

# 拟合模型
model.fit(X, y)

# 获取标准化回归系数
standardized_coefficients = model.coef_

# 打印标准化回归系数
print("\nStandardized Coefficients:")
for var, coef in zip(X.columns, standardized_coefficients):
    print(f"{var}: {coef}")

# 创建一个新的 DataFrame 来存储标准化数据和回归系数
result_df = df_standardized.copy()

# 添加标准化回归系数
coefficients_df = pd.DataFrame({
    'Variable': X.columns,
    'Standardized Coefficient': standardized_coefficients
})

# 保存结果到新的 Excel 文件
output_file_path = r'D:\pyCharm\project\files\phenomena\regression_equation.xlsx'
with pd.ExcelWriter(output_file_path) as writer:
    result_df.to_excel(writer, sheet_name='Standardized Data', index=False)
    coefficients_df.to_excel(writer, sheet_name='Coefficients', index=False)

print(f"\nResults saved to '{output_file_path}'")