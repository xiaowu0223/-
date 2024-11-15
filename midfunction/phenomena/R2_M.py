# import pandas as pd
# from sklearn.linear_model import LinearRegression
# from sklearn.metrics import r2_score
# import scipy.stats as stats
#
# def load_data(year, station_name):
#     """
#     根据年份和站台名称加载气象数据和NDVI数据。
#
#     参数:
#     year (int): 年份
#     station_name (str): 站台名称
#
#     返回:
#     tuple: 包含气象数据和NDVI数据的元组及输出文件路径
#     """
#     meteorological_path = fr'D:\pyCharm\project\files\phenomena\decadal\{year}_{station_name}_CH.csv'
#     ndvi_path = fr'F:\modisdata\MOD09GQ\re_5\{year}\results\results_{station_name}.csv'
#     output_file = fr'D:\pyCharm\project\files\phenomena\handled\result_{year}_{station_name}.csv'
#
#     meteorological_data = pd.read_csv(meteorological_path)
#     ndvi_data = pd.read_csv(ndvi_path)
#
#     return meteorological_data, ndvi_data, output_file
#
# def Pearson_Corr(year, station_name):
#     """
#     处理气象数据和NDVI数据，计算R^2值和皮尔逊相关系数，并保存结果。
#
#     参数:
#     year (int): 年份
#     station_name (str): 站台名称
#     """
#     # 加载数据
#     meteorological_data, ndvi_data, output_file = load_data(year, station_name)
#
#     # 提取自变量和因变量
#     X_columns = ['MEAN_TEMP', 'MAX_TEMP', 'MIN_TEMP', 'CUMULATIVE_PRCP', 'MEAN_WDSP', 'MEAN_DEWP', 'MEAN_VISIB',
#                  'MAX_MXSPD', 'MEAN_VAPOR_PRESSURE']
#     y_column = 'MEAN_NDVI'
#
#     # 初始化存储结果的字典
#     results_dict = {}
#
#     # 设定 NDVI 数据的时间单位范围
#     ndvi_start = 13
#     ndvi_end = 27
#
#     # 获取 NDVI 数据
#     ndvi_data_filtered = ndvi_data[(ndvi_data['UNIT_NUMBER'] >= ndvi_start) & (ndvi_data['UNIT_NUMBER'] <= ndvi_end)]
#     ndvi_values = ndvi_data_filtered[y_column].values
#
#     # 循环遍历每个时间窗口
#     for i in range(7):
#         # 当前气象数据的时间单位范围
#         meteo_start = ndvi_start - i
#         meteo_end = ndvi_end - i
#
#         # 获取当前时间窗口的气象数据
#         current_window_data = meteorological_data[
#             (meteorological_data['UNIT_NUMBER'] >= meteo_start) & (
#                         meteorological_data['UNIT_NUMBER'] <= meteo_end)].copy()
#
#         # 合并NDVI数据
#         merged_data = pd.merge(current_window_data, ndvi_data_filtered, on='UNIT_NUMBER', how='inner')
#
#         # 提取当前窗口内的NDVI值
#         y = merged_data[y_column].values
#
#         # 存储当前窗口的结果
#         window_results = []
#
#         # 对于每个自变量
#         for column in X_columns:
#             X = merged_data[[column]].values
#
#             # 创建线性回归模型
#             model = LinearRegression()
#
#             # 训练模型
#             model.fit(X, y)
#
#             # 预测
#             y_pred = model.predict(X)
#
#             # 计算 R^2 值
#             r2 = r2_score(y, y_pred)
#
#             # 计算皮尔逊相关系数
#             pearson_corr, _ = stats.pearsonr(X.flatten(), y)
#
#             # 时间单位
#             datarange = f'{meteo_start}--{meteo_end}'
#
#             window_results.append((column, r2, pearson_corr, datarange))
#
#         # 将当前窗口的结果存入字典
#         results_dict[f'{meteo_start}--{meteo_end}'] = window_results
#
#     # 将结果整理成 DataFrame
#     results_df = pd.DataFrame.from_dict(results_dict, orient='index').reset_index().melt(id_vars='index',
#                                                                                          var_name='Time Window',
#                                                                                          value_name='R2')
#
#     # 重命名列
#     results_df.rename(columns={'index': 'Variable'}, inplace=True)
#
#     # 展开结果，将 (column, r2, pearson_corr) 转换为多列
#     results_df[['Variable', 'R2', 'Pearson_Corr', 'datarange']] = pd.DataFrame(results_df['R2'].tolist(),
#                                                                                index=results_df.index)
#     results_df.drop(columns=['R2'], inplace=True)
#
#     # 保存结果到 CSV 文件
#     results_file_path = output_file
#     results_df.to_csv(results_file_path, index=False)
#     print(f"Results saved to '{results_file_path}'")
#
#     # # 输出每个时间窗口的 R^2 值
#     # print("\nR^2 values for each time window and variable:")
#     # print(results_df)
#
# def main():
#     # DARLAG DOULAN MADOI YUSHU
#     Pearson_Corr(year=2013, station_name='YUSHU')
#
# if __name__ == "__main__":
#     main()

import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
import scipy.stats as stats

def load_data(year, station_name):
    """
    根据年份和站台名称加载气象数据和NDVI数据。

    参数:
    year (int): 年份
    station_name (str): 站台名称

    返回:
    tuple: 包含气象数据和NDVI数据的元组及输出文件路径
    """
    meteorological_path = fr'D:\pyCharm\project\files\phenomena\decadal\{year}_{station_name}_CH.csv'
    ndvi_path = fr'F:\modisdata\MOD09GQ\re_5\{year}\results\results_{station_name}.csv'
    output_file = fr'D:\pyCharm\project\files\phenomena\handled\result_{year}_{station_name}.csv'

    meteorological_data = pd.read_csv(meteorological_path)
    ndvi_data = pd.read_csv(ndvi_path)

    return meteorological_data, ndvi_data, output_file

def Pearson_Corr(year, station_name):
    """
    处理气象数据和NDVI数据，计算R^2值、皮尔逊相关系数及其p值，并保存结果。

    参数:
    year (int): 年份
    station_name (str): 站台名称
    """
    # 加载数据
    meteorological_data, ndvi_data, output_file = load_data(year, station_name)

    # 提取自变量和因变量
    X_columns = ['MEAN_TEMP', 'MAX_TEMP', 'MIN_TEMP', 'CUMULATIVE_PRCP', 'MEAN_WDSP', 'MEAN_DEWP', 'MEAN_VISIB',
                 'MAX_MXSPD', 'MEAN_VAPOR_PRESSURE']
    y_column = 'MEAN_NDVI'

    # 初始化存储结果的字典
    results_dict = {}

    # 设定 NDVI 数据的时间单位范围
    ndvi_start = 13
    ndvi_end = 27

    # 获取 NDVI 数据
    ndvi_data_filtered = ndvi_data[(ndvi_data['UNIT_NUMBER'] >= ndvi_start) & (ndvi_data['UNIT_NUMBER'] <= ndvi_end)]
    ndvi_values = ndvi_data_filtered[y_column].values

    # 循环遍历每个时间窗口
    for i in range(7):
        # 当前气象数据的时间单位范围
        meteo_start = ndvi_start - i
        meteo_end = ndvi_end - i

        # 获取当前时间窗口的气象数据
        current_window_data = meteorological_data[
            (meteorological_data['UNIT_NUMBER'] >= meteo_start) & (
                        meteorological_data['UNIT_NUMBER'] <= meteo_end)].copy()

        # 合并NDVI数据
        merged_data = pd.merge(current_window_data, ndvi_data_filtered, on='UNIT_NUMBER', how='inner')

        # 提取当前窗口内的NDVI值
        y = merged_data[y_column].values

        # 存储当前窗口的结果
        window_results = []

        # 对于每个自变量
        for column in X_columns:
            X = merged_data[[column]].values

            # 创建线性回归模型
            model = LinearRegression()

            # 训练模型
            model.fit(X, y)

            # 预测
            y_pred = model.predict(X)

            # 计算 R^2 值
            r2 = r2_score(y, y_pred)

            # 计算皮尔逊相关系数及其p值
            pearson_corr, p_value = stats.pearsonr(X.flatten(), y)

            # 时间单位
            datarange = f'{meteo_start}--{meteo_end}'

            window_results.append((column, r2, pearson_corr, p_value, datarange))

        # 将当前窗口的结果存入字典
        results_dict[f'{meteo_start}--{meteo_end}'] = window_results

    # 将结果整理成 DataFrame
    results_df = pd.DataFrame.from_dict(results_dict, orient='index').reset_index().melt(id_vars='index',
                                                                                         var_name='Time Window',
                                                                                         value_name='R2')

    # 重命名列
    results_df.rename(columns={'index': 'Variable'}, inplace=True)

    # 展开结果，将 (column, r2, pearson_corr, p_value) 转换为多列
    results_df[['Variable', 'R2', 'Pearson_Corr', 'P_Value', 'datarange']] = pd.DataFrame(results_df['R2'].tolist(),
                                                                                          index=results_df.index)
    results_df.drop(columns=['R2'], inplace=True)

    # 保存结果到 CSV 文件
    results_file_path = output_file
    results_df.to_csv(results_file_path, index=False)
    print(f"Results saved to '{results_file_path}'")

def main():
    # DARLAG DOULAN MADOI YUSHU
    Pearson_Corr(year=2013, station_name='YUSHU')

if __name__ == "__main__":
    main()