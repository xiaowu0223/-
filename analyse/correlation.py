import pandas as pd
import numpy as np
from statsmodels.formula.api import ols
from statsmodels.stats.outliers_influence import variance_inflation_factor
import statsmodels.api as sm
'''
逐步回归，使用时滞数据，计算不同因子的协同效应
'''
# 读取 Excel 文件
file_path = r'D:\pyCharm\project\files\phenomena\temperature_data.xlsx'
df = pd.read_excel(file_path)

# 显示原始数据
print("Original Data:")
print(df.head())

# 提取年份和NDVI数据
years = df['year']
ndvi_values = df[['ndvi_1', 'ndvi_2', 'ndvi_3', 'ndvi_4', 'ndvi_5', 'ndvi_6', 'ndvi_7', 'ndvi_8', 'ndvi_9', 'ndvi_10',
                  'ndvi_11', 'ndvi_12', 'ndvi_13', 'ndvi_14', 'ndvi_15', 'ndvi_16', 'ndvi_17', 'ndvi_18', 'ndvi_19',
                  'ndvi_20', 'ndvi_21', 'ndvi_22', 'ndvi_23', 'ndvi_24', 'ndvi_25', 'ndvi_26', 'ndvi_27', 'ndvi_28',
                  'ndvi_29', 'ndvi_30', 'ndvi_31', 'ndvi_32', 'ndvi_33', 'ndvi_34', 'ndvi_35', 'ndvi_36']]

# 定义生长季节的NDVI值（13-27）
ndvi_growing_season = ndvi_values.iloc[:, 12:27]  # 13-27 对应于索引 12-26

# 提取气候因子数据
climate_factors = {
    'temperature': df[
        ['day_11', 'day_12', 'day_13', 'day_14', 'day_15', 'day_16', 'day_17', 'day_18', 'day_19', 'day_20',
         'day_21', 'day_22', 'day_23', 'day_24', 'day_25']],
    'vapor_pressure': df[
        ['day_10', 'day_11', 'day_12', 'day_13', 'day_14', 'day_15', 'day_16', 'day_17', 'day_18', 'day_19',
         'day_20', 'day_21', 'day_22', 'day_23', 'day_24']],
    'sunshine_hours': df[
        ['day_10', 'day_11', 'day_12', 'day_13', 'day_14', 'day_15', 'day_16', 'day_17', 'day_18', 'day_19',
         'day_20', 'day_21', 'day_22', 'day_23', 'day_24']],
    'precipitation': df[
        ['day_8', 'day_9', 'day_10', 'day_11', 'day_12', 'day_13', 'day_14', 'day_15', 'day_16', 'day_17',
         'day_18', 'day_19', 'day_20', 'day_21', 'day_22']],
    'wind_speed': df[
        ['day_12', 'day_13', 'day_14', 'day_15', 'day_16', 'day_17', 'day_18', 'day_19', 'day_20', 'day_21',
         'day_22', 'day_23', 'day_24', 'day_25', 'day_26']]
}


# 逐步回归分析
def stepwise_regression(X, y):
    X = sm.add_constant(X)  # 添加常数项
    model = sm.OLS(y, X).fit()
    return model


# 存储逐步回归结果
stepwise_results = []

for year in range(1982, 2001):
    if year == 1994:
        continue  # 跳过1994年，因为没有资料

    year_mask = (df['year'] == year)
    year_ndvi = ndvi_growing_season[year_mask]

    for climate_factor_name, climate_factor_data in climate_factors.items():
        year_climate_factor = climate_factor_data[year_mask]

        for lag in range(year_climate_factor.shape[1]):
            X = year_climate_factor.iloc[:, [lag]]
            y = year_ndvi.iloc[:, 0]  # 使用第1个单位时间的NDVI值作为因变量

            model = stepwise_regression(X, y)
            stepwise_results.append({
                'Year': year,
                'Climate Factor': climate_factor_name,
                'Lag': lag + 1,
                'R-squared': model.rsquared,
                'Adj. R-squared': model.rsquared_adj,
                'P-value': model.f_pvalue,
                'Coefficients': model.params[1],  # 不包括常数项
                'VIF': variance_inflation_factor(X.values, 1)
            })

# 将结果保存到新的 DataFrame
stepwise_results_df = pd.DataFrame(stepwise_results)

# 打印结果
print("\nStepwise Regression Results:")
print(stepwise_results_df)

# 保存结果到新的 Excel 文件
output_file_path = 'stepwise_regression_results.xlsx'
with pd.ExcelWriter(output_file_path) as writer:
    stepwise_results_df.to_excel(writer, sheet_name='Stepwise Regression Results', index=False)

print(f"\nResults saved to '{output_file_path}'")