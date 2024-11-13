import os
import pandas as pd
import numpy as np

base_dir = r'D:\pyCharm\project\files\phenomena\ori'
output_dir = r'D:\pyCharm\project\files\phenomena\decadal'

def antoine_equation(T, A, B, C):
    """ 使用安托万方程计算饱和蒸汽压 """
    return 10 ** (A - B / (C + T))

def calculate_vapor_pressure_from_dew_point(dew_point_celsius):
    """ 使用露点温度计算实际蒸汽压 """
    # 安托万方程参数（以水为例）
    A = 8.07131
    B = 1730.63
    C = 233.426
    # 计算饱和蒸汽压
    vapor_pressure = antoine_equation(dew_point_celsius, A, B, C)
    return vapor_pressure

def process_file(file_path):
    # 读取文件，指定分隔符
    df = pd.read_csv(file_path, delimiter=',')

    # 检查 'DATE' 列是否存在
    if 'DATE' not in df.columns:
        raise ValueError(f"文件 {file_path} 中没有 'DATE' 列")

    # 转换日期列
    df['DATE'] = pd.to_datetime(df['DATE'], format='%Y-%m-%d', errors='coerce')

    # 检查日期列是否有缺失值
    if df['DATE'].isnull().any():
        raise ValueError(f"文件 {file_path} 中的 'DATE' 列有缺失值或无效值")

    # 提取年份和站点名称
    year = df['DATE'].dt.year.iloc[0]
    station_name = df['NAME'].iloc[0]

    # 定义填充值阈值
    fill_value_threshold = 99

    # 替换所有可能包含填充值的列
    columns_to_check = ['TEMP', 'MAX', 'MIN', 'DEWP', 'SLP', 'STP', 'VISIB', 'WDSP', 'MXSPD', 'GUST', 'PRCP', 'SNDP']
    for col in columns_to_check:
        df.loc[df[col] >= fill_value_threshold, col] = 0

    # 数据预处理
    # 将温度单位从华氏度转换为摄氏度
    df['TEMP'] = (df['TEMP'] - 32) * 5 / 9
    df['MAX'] = (df['MAX'] - 32) * 5 / 9
    df['MIN'] = (df['MIN'] - 32) * 5 / 9

    # 将露点单位从华氏度转换为摄氏度
    df['DEWP'] = (df['DEWP'] - 32) * 5 / 9

    # 将海平面气压单位从毫巴转换为百帕
    df['SLP'] = df['SLP']

    # 将站压力单位从毫巴转换为百帕
    df['STP'] = df['STP']

    # 将能见度单位从英里转换为千米
    df['VISIB'] = df['VISIB'] * 1.60934

    # 将风速单位从节转换为米/秒
    df['WDSP'] = df['WDSP'] * 0.514444
    df['MXSPD'] = df['MXSPD'] * 0.514444
    df['GUST'] = df['GUST'] * 0.514444

    # 将降水量单位从0.01英寸转换为毫米
    df['PRCP'] = df['PRCP'] * 0.254

    # 将积雪厚度单位从0.1英寸转换为厘米
    df['SNDP'] = df['SNDP'] * 2.54

    # 计算实际蒸汽压
    df['VAPOR_PRESSURE'] = df['DEWP'].apply(calculate_vapor_pressure_from_dew_point)

    # 按月份分组，处理每个月的10天周期
    monthly_groups = df.groupby(df['DATE'].dt.to_period('M'))

    decadal_stats_list = []

    # 初始化单位数据编号
    unit_number = 1

    for month, group in monthly_groups:
        # 计算10天周期
        group['DECAD'] = (group['DATE'].dt.day - 1) // 10 + 1

        # 获取每个月的最后一个10天周期
        last_decad = group['DECAD'].max()

        # 如果存在第四个10天周期，则将其合并到第三个10天周期
        if last_decad > 3:
            group.loc[group['DECAD'] == last_decad, 'DECAD'] = 3

        # 计算10天周期的统计数据
        decadal_stats = group.groupby('DECAD').agg({
            'TEMP': 'mean',  # 平均气温
            'MAX': 'max',    # 最高气温
            'MIN': 'min',    # 最低气温
            'PRCP': 'sum',   # 累计降水
            'WDSP': 'mean',  # 平均风速
            'SNDP': 'max',   # 最大积雪深度
            'DEWP': 'mean',  # 平均露点
            'SLP': 'mean',   # 平均海平面气压
            'STP': 'mean',   # 平均站压力
            'VISIB': 'mean', # 平均能见度
            'MXSPD': 'max',  # 最大持续风速
            'GUST': 'max',   # 最大阵风
            'VAPOR_PRESSURE': 'mean'  # 平均蒸汽压
        }).reset_index()

        # 重命名列
        decadal_stats.rename(columns={
            'TEMP': 'MEAN_TEMP',
            'MAX': 'MAX_TEMP',
            'MIN': 'MIN_TEMP',
            'PRCP': 'CUMULATIVE_PRCP',
            'WDSP': 'MEAN_WDSP',
            'SNDP': 'MAX_SNDP',
            'DEWP': 'MEAN_DEWP',
            'SLP': 'MEAN_SLP',
            'STP': 'MEAN_STP',
            'VISIB': 'MEAN_VISIB',
            'MXSPD': 'MAX_MXSPD',
            'GUST': 'MAX_GUST',
            'VAPOR_PRESSURE': 'MEAN_VAPOR_PRESSURE'
        }, inplace=True)

        # 添加年份和站点名称
        decadal_stats['YEAR'] = year
        decadal_stats['STATION_NAME'] = station_name

        # 添加月份
        decadal_stats['MONTH'] = month.start_time.month

        # 添加单位数据编号
        decadal_stats['UNIT_NUMBER'] = range(unit_number, unit_number + len(decadal_stats))
        unit_number += len(decadal_stats)

        decadal_stats_list.append(decadal_stats)

    # 合并所有月份的10天周期数据
    decadal_stats = pd.concat(decadal_stats_list, ignore_index=True)

    # 保存结果
    output_filename = f"{year}_{station_name.replace(', ', '_')}.csv"
    output_path = os.path.join(output_dir, output_filename)
    decadal_stats.to_csv(output_path, index=False)

def main():
    # 确保输出目录存在
    os.makedirs(output_dir, exist_ok=True)
    print(base_dir)
    # 遍历所有文件夹和文件
    for root, dirs, files in os.walk(base_dir):
        for file in files:
            if file.endswith('.csv'):
                file_path = os.path.join(root, file)
                try:
                    process_file(file_path)
                    print(f"处理完成，结果{file_path}已保存到 {output_dir}")
                except Exception as e:
                    print(f"处理文件 {file_path} 时出错: {e}")

if __name__ == "__main__":
    main()