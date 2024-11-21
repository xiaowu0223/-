# import numpy as np
# import pandas as pd
# from scipy import stats
#
# def partial_corr(C):
#     """
#     计算偏相关系数矩阵
#     :param C: 相关系数矩阵
#     :return: 偏相关系数矩阵
#     """
#     p = C.shape[0]
#     P_corr = np.zeros((p, p), dtype=float)
#     for i in range(p):
#         for j in range(i + 1, p):
#             idx = np.ones(p, dtype=bool)
#             idx[i] = False
#             idx[j] = False
#             beta_i = np.linalg.lstsq(C[idx, :][:, idx], C[idx, :][:, i], rcond=None)[0]
#             beta_j = np.linalg.lstsq(C[idx, :][:, idx], C[idx, :][:, j], rcond=None)[0]
#
#             res_i = C[i, idx] - (C[idx, idx].dot(beta_i))
#             res_j = C[j, idx] - (C[idx, idx].dot(beta_j))
#
#             P_corr[i, j] = P_corr[j, i] = res_i.dot(res_j) / np.sqrt(res_i.dot(res_i) * res_j.dot(res_j))
#
#     return P_corr

# def t_test(P_corr, n, k):
#     """
#     计算t检验值
#     :param P_corr: 偏相关系数矩阵
#     :param n: 样本数量
#     :param k: PCC的阶数
#     :return: t检验值矩阵
#     """
#     df = n - k - 2
#     t_values = P_corr * np.sqrt(df / (1 - P_corr ** 2))
#     return t_values
#
# # 读取CSV文件
# file_path = r'D:\pyCharm\project\files\phenomena\1.csv'
# data = pd.read_csv(file_path)
#
# # 提取因变量和自变量
# ndvi = data['MEAN_NDVI'].values
# temperature = data['MEAN_TEMP'].values
# precipitation = data['CUMULATIVE_PRCP'].values
# wind_speed = data['MEAN_WDSP'].values
# vapor_pressure = data['MEAN_VAPOR_PRESSURE'].values
#
# # 将数据组合成一个二维数组
# data_array = np.column_stack((ndvi, temperature, precipitation, wind_speed, vapor_pressure))
#
# # 计算相关系数矩阵
# C = np.corrcoef(data_array, rowvar=False)
#
# # 计算偏相关系数矩阵
# # P_corr = partial_corr(C)
#
# # 样本数量
# n = data_array.shape[0]
#
# # 因子数量
# k = data_array.shape[1] - 1
#
# # # 计算t检验值
# # t_values = t_test(P_corr, n, k)
#
# # 输出结果
# print("相关系数矩阵:\n", C)
# print("偏相关系数矩阵:\n", P_corr)
# print("t检验值矩阵:\n", t_values)
#
# # 检查显著性（假设显著性水平为0.05）
# alpha = 0.05
# df = n - k - 2
# critical_t = stats.t.ppf(1 - alpha / 2, df)
# significant = np.abs(t_values) > critical_t
#
# print("显著性矩阵 (True表示显著):\n", significant)

# -*- coding: utf-8 -*-
"""
Created on Wed Nov 29 15:20:24 2023
@author: Administrator
"""
import numpy as np
import pandas as pd


def cal_partial_corr(df):
    """
    计算一阶偏相关系数
    :param df: 包含三个特征向量的DataFrame
    :return: x1和x2在控制x3后的偏相关系数
    """
    df.columns = ['a', 'b', 'c']
    r_ab = df.a.corr(df.b)
    r_ac = df.a.corr(df.c)
    r_bc = df.b.corr(df.c)

    # 避免除以零
    denominator = np.sqrt((1 - r_ac ** 2) * (1 - r_bc ** 2))
    if denominator == 0:
        return np.nan

    r_ab_c = (r_ab - r_ac * r_bc) / denominator
    return r_ab_c


def cal_multisteps_partial_corr(df):
    """
    计算多阶偏相关系数
    :param df: 包含多个特征向量的DataFrame
    :return: x1和x2在控制其他特征后的偏相关系数
    """
    cols_pick = df.columns.values.tolist()
    n_div = df.shape[1]

    if n_div == 3:  # 一阶
        r_steps = cal_partial_corr(df)
    elif n_div == 4:  # 二阶
        r_ab_cd = cal_partial_corr(df.iloc[:, :-1])

        col1 = [cols_pick[0], cols_pick[-1], cols_pick[2]]
        r_ae_cd = cal_partial_corr(df[col1])

        col2 = [cols_pick[1], cols_pick[-1], cols_pick[2]]
        r_be_cd = cal_partial_corr(df[col2])

        # 避免除以零
        denominator = np.sqrt((1 - r_ae_cd ** 2) * (1 - r_be_cd ** 2))
        if denominator == 0:
            return np.nan

        r_steps = (r_ab_cd - r_ae_cd * r_be_cd) / denominator
    elif n_div > 4:  # 多阶
        r_ab_cd = cal_multisteps_partial_corr(df.iloc[:, :-1])

        col_1 = [cols_pick[0], cols_pick[-1]]
        dfs_aecd = pd.merge(df[col_1], df[cols_pick[2:-1]], how='left', left_index=True, right_index=True)
        r_ae_cd = cal_multisteps_partial_corr(dfs_aecd)

        col_2 = [cols_pick[1], cols_pick[-1]]
        dfs_becd = pd.merge(df[col_2], df[cols_pick[2:-1]], how='left', left_index=True, right_index=True)
        r_be_cd = cal_multisteps_partial_corr(dfs_becd)

        # 避免除以零
        denominator = np.sqrt((1 - r_ae_cd ** 2) * (1 - r_be_cd ** 2))
        if denominator == 0:
            return np.nan

        r_steps = (r_ab_cd - r_ae_cd * r_be_cd) / denominator
    return r_steps


# 读取CSV文件
df_all = pd.read_csv(r'D:\pyCharm\project\files\phenomena\1.csv')
df_all.dropna(how='all', axis=1, inplace=True)

# 选择需要计算偏相关系数的特征
cols_pick = ['x1', 'x2', 'x3', 'x4', 'x5']
r_ab_cde = cal_multisteps_partial_corr(df_all[cols_pick])  # 计算x1和x2在控制其他特征x3, x4, x5, x6后的偏相关系数

# 打印结果
print(r_ab_cde)