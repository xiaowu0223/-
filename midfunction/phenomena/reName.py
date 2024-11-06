import pandas as pd
import os
from glob import glob
import chardet

"""
按站点及年份重命名
"""

# 定义输入和输出目录
input_directory = R'D:\pyCharm\project\files\phenomena\都兰'
output_directory = R'D:\pyCharm\project\files\phenomena\handled'

# 确保输出目录存在
os.makedirs(output_directory, exist_ok=True)

# 获取所有CSV文件
csv_files = glob(os.path.join(input_directory, '*.csv'))

# 创建一个字典来记录每个站点和年份的文件计数
file_count = {}

# 遍历每个CSV文件
for csv_file in csv_files:
    # 自动检测文件编码
    with open(csv_file, 'rb') as f:
        result = chardet.detect(f.read())
        encoding = result['encoding']

    try:
        # 读取CSV文件，指定检测到的编码方式
        df = pd.read_csv(csv_file, encoding=encoding)
    except UnicodeDecodeError:
        print(f"无法解码文件 {csv_file}，检测到的编码为 {encoding}。")
        continue

    # 确保日期列是datetime类型
    df['DATE'] = pd.to_datetime(df['DATE'])

    # 提取年份
    df['YEAR'] = df['DATE'].dt.year

    # 获取站点ID
    station_id = df['NAME'].iloc[0]

    # 按年份分组
    for year, group in df.groupby('YEAR'):
        # 构建文件名
        base_filename = f"{station_id}_{year}"
        if base_filename in file_count:
            file_count[base_filename] += 1
            filename = f"{base_filename}-{file_count[base_filename]}.csv"
        else:
            file_count[base_filename] = 0
            filename = f"{base_filename}.csv"

        # 定义保存路径
        save_path = os.path.join(output_directory, filename)

        # 保存为CSV文件
        group.to_csv(save_path, index=False)

print("数据处理完成，文件已保存。")