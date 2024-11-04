import os
import pandas as pd
import numpy as np
import shutil


def process_csv(file_path, filename):
    # 尝试不同的编码格式
    encodings = ['utf-8', 'latin1', 'gbk']
    for encoding in encodings:
        try:
            df = pd.read_csv(file_path, encoding=encoding)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValueError(f"Unable to read file {file_path} with any of the specified encodings")

    # 提取 LATITUDE, LONGITUDE, ELEVATION 列
    if 'LATITUDE' in df.columns and 'LONGITUDE' in df.columns and 'ELEVATION' in df.columns:
        location_data = df[['LATITUDE', 'LONGITUDE', 'ELEVATION']].drop_duplicates().iloc[0]
    else:
        raise ValueError(f"File {file_path} does not contain LATITUDE, LONGITUDE, or ELEVATION columns")

    # 添加文件名列
    df['FILENAME'] = filename

    # 数据预处理
    # 将温度单位从0.1华氏度转换为摄氏度
    df['TEMP'] = (df['TEMP'] - 32) * 5 / 9
    df['MAX'] = (df['MAX'] - 32) * 5 / 9
    df['MIN'] = (df['MIN'] - 32) * 5 / 9

    # 将露点单位从0.1华氏度转换为摄氏度
    df['DEWP'] = (df['DEWP'] - 32) * 5 / 9

    # 将海平面气压单位从0.1毫巴转换为百帕
    df['SLP'] = df['SLP']

    # 将站压力单位从0.1毫巴转换为百帕
    df['STP'] = df['STP']

    # 将能见度单位从0.1英里转换为千米
    df['VISIB'] = df['VISIB'] * 1.60934

    # 将风速单位从0.1节转换为米/秒
    df['WDSP'] = df['WDSP'] * 0.514444
    df['MXSPD'] = df['MXSPD'] * 0.514444
    df['GUST'] = df['GUST'] * 0.514444

    # 将降水量单位从0.01英寸转换为毫米
    df['PRCP'] = df['PRCP'] * 100.0 * 25.4

    # 将积雪厚度单位从0.1英寸转换为厘米
    df['SNDP'] = df['SNDP'] * 2.54

    # 计算年数据
    df['DATE'] = pd.to_datetime(df['DATE'])
    df.set_index('DATE', inplace=True)

    yearly_data = df.groupby([df.index.year, 'STATION', 'FILENAME']).agg({
        'TEMP': 'mean',  # 年平均温度
        'DEWP': 'mean',  # 年平均露点
        'SLP': 'mean',  # 年平均海平面气压
        'STP': 'mean',  # 年平均站压力
        'VISIB': 'mean',  # 年平均能见度
        'WDSP': 'mean',  # 年平均风速
        'MXSPD': 'max',  # 年最大持续风速
        'GUST': 'max',  # 年最大阵风
        'MAX': 'max',  # 年最高温度
        'MIN': 'min',  # 年最低温度
        'PRCP': 'sum',  # 年累计降水量
        'SNDP': 'max'  # 年最大积雪厚度
    }).reset_index()

    yearly_data.rename(columns={
        'DATE': 'YEAR',
        'TEMP': 'MEAN_TEMP_C',
        'DEWP': 'MEAN_DEWP_C',
        'SLP': 'MEAN_SLP_hPa',
        'STP': 'MEAN_STP_hPa',
        'VISIB': 'MEAN_VISIB_km',
        'WDSP': 'MEAN_WDSP_m/s',
        'MXSPD': 'MAX_MXSPD_m/s',
        'GUST': 'MAX_GUST_m/s',
        'MAX': 'MAX_TEMP_C',
        'MIN': 'MIN_TEMP_C',
        'PRCP': 'TOTAL_PRCP_mm',
        'SNDP': 'MAX_SNDP_cm'
    }, inplace=True)

    # 将 LATITUDE, LONGITUDE, ELEVATION 列添加到 yearly_data 中
    yearly_data['LATITUDE'] = location_data['LATITUDE']
    yearly_data['LONGITUDE'] = location_data['LONGITUDE']
    yearly_data['ELEVATION'] = location_data['ELEVATION']

    return yearly_data


def main():
    base_dir = r'D:\pyCharm\project\files\phenomena\ori'
    output_dir = r'D:\pyCharm\project\files\phenomena\handled'

    # 确保输出目录存在
    os.makedirs(output_dir, exist_ok=True)

    # 遍历所有文件夹和文件
    for root, dirs, files in os.walk(base_dir):
        for file in files:
            if file.endswith('.csv'):
                file_path = os.path.join(root, file)
                try:
                    yearly_data = process_csv(file_path, file)

                    # 按年份保存数据
                    for year, group in yearly_data.groupby('YEAR'):
                        output_file_path = os.path.join(output_dir, f'{year}_yearly_data.csv')
                        temp_file_path = os.path.join(output_dir, f'{year}_temp_yearly_data.csv')

                        if os.path.exists(output_file_path):
                            existing_data = pd.read_csv(output_file_path)
                            combined_data = pd.concat([existing_data, group])
                            combined_data.to_csv(temp_file_path, index=False)
                            shutil.move(temp_file_path, output_file_path)
                        else:
                            group.to_csv(output_file_path, index=False)
                except Exception as e:
                    print(f"处理文件 {file_path} 时出错: {e}")

    print(f"处理完成，结果已保存到 {output_dir}")


if __name__ == "__main__":
    main()