import pandas as pd
import numpy as np
import statsmodels.api as sm
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.metrics import r2_score
import seaborn as sns
import matplotlib.pyplot as plt
from statsmodels.stats.outliers_influence import variance_inflation_factor

# 读取 Excel 文件
file_path = r'D:\pyCharm\project\files\phenomena\est.csv'
df = pd.read_csv(file_path)

# 显示原始数据
print("Original Data:")
print(df.head())

# 检查并处理缺失值
print("\nChecking for missing values:")
print(df.isnull().sum())

# 删除包含缺失值的行
df.dropna(inplace=True)

# 选择参与回归的自变量 MEAN_TEMP, CUMULATIVE_PRCP, MEAN_WDSP
X = df[['MEAN_TEMP', 'CUMULATIVE_PRCP', 'MEAN_WDSP']]

# 假设因变量是 'MEAN_NDVI'
y = df['MEAN_NDVI']

# 标准化自变量数据
scaler = StandardScaler()
X_standardized = scaler.fit_transform(X)

# 创建 Ridge 回归模型
ridge_model = Ridge(alpha=1.0)

# 拟合模型
ridge_model.fit(X_standardized, y)

# 获取回归系数
ridge_coefficients = ridge_model.coef_

# 打印标准化回归系数
print("\nRidge Regression Coefficients:")
for var, coef in zip(X.columns, ridge_coefficients):
    print(f"{var}: Coefficient = {coef}")

# 计算 R^2 值
y_pred = ridge_model.predict(X_standardized)
r2 = r2_score(y, y_pred)
print(f"\nR^2 Value: {r2}")

# 检查相关性
correlation_matrix = df.corr()
print("\nCorrelation Matrix:")
print(correlation_matrix)

# 可视化相关性矩阵
plt.figure(figsize=(10, 8))
sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm')
plt.title('Correlation Matrix')
plt.show()

# 检查多重共线性
vif_data = pd.DataFrame()
vif_data["Variable"] = X.columns
vif_data["VIF"] = [variance_inflation_factor(X.values, i) for i in range(X.shape[1])]
print("\nVariance Inflation Factor (VIF):")
print(vif_data)

# 创建一个新的 DataFrame 来存储参与回归的数据
result_df = X.copy()
result_df['MEAN_NDVI'] = y

# 添加标准化回归系数和R^2值到结果 DataFrame
coefficients_df = pd.DataFrame({
    'Variable': X.columns,
    'Ridge Coefficient': ridge_coefficients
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

    # 保存标准化回归系数和R^2值
    coefficients_df.to_excel(writer, sheet_name='Coefficients', index=False)

print(f"\nResults saved to '{output_file_path}'")