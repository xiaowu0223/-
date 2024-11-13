import pandas as pd
import statsmodels.api as sm
from sklearn.preprocessing import StandardScaler

# 读取  文件
file_path = r'D:\pyCharm\project\files\phenomena\test.csv'
df = pd.read_csv(file_path)

# 选择自变量和因变量
X = df[['MEAN_TEMP', 'CUMULATIVE_PRCP', 'MEAN_WDSP', 'MEAN_VAPOR_PRESSURE']]
y = df['MEAN_NDVI']

# 标准化数据
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
y_scaled = scaler.fit_transform(y.values.reshape(-1, 1)).flatten()

# 定义逐步回归函数
def stepwise_selection(X, y, initial_list=[], threshold_in=0.01, threshold_out=0.05, verbose=True):
    included = list(initial_list)
    while True:
        changed = False
        # 前向步骤
        excluded = list(set(X.columns) - set(included))
        new_pval = pd.Series(index=excluded, dtype=float)
        for new_column in excluded:
            model = sm.OLS(y, sm.add_constant(X[included + [new_column]])).fit()
            new_pval[new_column] = model.pvalues[new_column]
        best_pval = new_pval.min()
        if best_pval < threshold_in:
            best_feature = new_pval.idxmin()
            included.append(best_feature)
            changed = True
            if verbose:
                print('Add  {:30} with p-value {:.6}'.format(best_feature, best_pval))

        # 后向步骤
        model = sm.OLS(y, sm.add_constant(X[included])).fit()
        pvalues = model.pvalues.iloc[1:]
        worst_pval = pvalues.max()
        if worst_pval > threshold_out:
            changed = True
            worst_feature = pvalues.idxmax()
            included.remove(worst_feature)
            if verbose:
                print('Drop {:30} with p-value {:.6}'.format(worst_feature, worst_pval))

        if not changed:
            break

    return included

# 进行逐步回归
selected_features = stepwise_selection(pd.DataFrame(X_scaled, columns=X.columns), y_scaled)

# 构建最终模型
final_X = pd.DataFrame(X_scaled, columns=X.columns)[selected_features]
final_model = sm.OLS(y_scaled, sm.add_constant(final_X)).fit()

# 输出模型摘要
print(final_model.summary())

# 输出标准化逐步回归系数
standardized_coefficients = final_model.params[1:]  # 排除常数项
print("\nStandardized Stepwise Regression Coefficients:")
for feature, coeff in zip(selected_features, standardized_coefficients):
    print(f"{feature}: {coeff:.6f}")
