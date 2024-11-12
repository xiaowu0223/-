import pandas as pd
import numpy as np
import statsmodels.api as sm
from sklearn.preprocessing import StandardScaler
'''
多元回归(气温/降水/日照），与7/8月平均ndvi回归。
'''
# 读取 Excel 文件
file_path = r'D:\pyCharm\project\files\phenomena\test.csv'
df = pd.read_csv(file_path)

# 显示原始数据
print("Original Data:")
print(df.head())

# 选择参与回归的自变量
# X = df[['temperature', 'precipitation']]
X = df[[ 'MEAN_TEMP','MEAN_WDSP']]
# MEAN_TEMP	MAX_TEMP	MIN_TEMP	CUMULATIVE_PRCP	MEAN_WDSP	MEAN_DEWP	MEAN_STP	MEAN_VISIB	MAX_MXSPD
# 假设因变量是 'ndvi'
y = df['MEAN_NDVI']

# 标准化自变量数据
scaler = StandardScaler()
X_standardized = scaler.fit_transform(X)

# 创建常数项
X_standardized_with_const = sm.add_constant(X_standardized)

# 创建线性回归模型
model = sm.OLS(y, X_standardized_with_const)

# 拟合模型
results = model.fit()

# 获取标准化回归系数和p值
standardized_coefficients = results.params[1:]  # 排除常数项
p_values = results.pvalues[1:]  # 排除常数项

# 打印标准化回归系数和p值
print("\nStandardized Coefficients and P-values:")
for var, coef, p_value in zip(X.columns, standardized_coefficients, p_values):
    print(f"{var}: Coefficient = {coef}, P-value = {p_value}")

# 创建一个新的 DataFrame 来存储参与回归的数据
result_df = X.copy()
result_df['ndvi'] = y

# 获取标准化回归系数和p值
standardized_coefficients = results.params[1:]  # 排除常数项
p_values = results.pvalues[1:].round(6)  # 排除常数项并保留六位小数

# 打印标准化回归系数和p值
print("\nStandardized Coefficients and P-values:")
for var, coef, p_value in zip(X.columns, standardized_coefficients, p_values):
    print(f"{var}: Coefficient = {coef}, P-value = {p_value}")

# 创建一个新的 DataFrame 来存储参与回归的数据
result_df = X.copy()
result_df['ndvi'] = y

# 添加标准化回归系数和p值到结果 DataFrame
coefficients_df = pd.DataFrame({
    'Variable': X.columns,
    'Standardized Coefficient': standardized_coefficients,
    'P-value': p_values
})

# 创建一个 ExcelWriter 对象
output_file_path = r'D:\pyCharm\project\files\phenomena\xxy.xlsx'
with pd.ExcelWriter(output_file_path) as writer:
    # 保存原始数据
    df.to_excel(writer, sheet_name='Original Data', index=False)

    # 保存标准化后的数据
    standardized_data_df = pd.DataFrame(X_standardized, columns=X.columns)
    standardized_data_df.to_excel(writer, sheet_name='Standardized Data', index=False)

    # 保存参与回归的数据
    result_df.to_excel(writer, sheet_name='Data for Regression', index=False)

    # 保存标准化回归系数和p值
    coefficients_df.to_excel(writer, sheet_name='Coefficients', index=False)

print(f"\nResults saved to '{output_file_path}'")