import pandas as pd
import rasterio
import numpy as np
from rasterio.windows import from_bounds
from pyproj import Transformer

# 读取 Excel 文件
excel_file = r'D:\pyCharm\project\files\phenomena\station.xlsx'
df = pd.read_excel(excel_file)
# 确保日期列是datetime类型
df['DATE'] = pd.to_datetime(df['DATE'])

# 读取 NDVI 遥感图像
input_raster = r'F:\landsat\lan_03_ndvi\134035_20131203.tif'
with rasterio.open(input_raster) as src:
    ndvi = src.read(1)  # 假设 NDVI 数据在第一个波段
    transform = src.transform
    crs = src.crs


def extract_ndvi_around_station(station_lat, station_lon, ndvi, transform, crs):
    # 将经纬度转换为 UTM 坐标
    transformer = Transformer.from_crs('EPSG:4326', crs, always_xy=True)
    station_x, station_y = transformer.transform(station_lon, station_lat)

    # 计算窗口边界
    side_length = 24000  # 576 km² 的边长约为 24 km
    half_side = side_length / 2
    left = station_x - half_side
    bottom = station_y - half_side
    right = station_x + half_side
    top = station_y + half_side

    # 创建窗口
    window = from_bounds(left, bottom, right, top, transform)

    # 读取窗口内的 NDVI 数据
    ndvi_window = ndvi[window.toslices()]

    # 计算平均值
    mean_ndvi = np.nanmean(ndvi_window)
    return mean_ndvi


# 计算每个站点的 NDVI 平均值
results = []

for index, row in df.iterrows():
    station_lat = row['LATITUDE']
    station_lon = row['LONGITUDE']
    station_name = row['STATION']
    year = row['DATE'].year

    mean_ndvi = extract_ndvi_around_station(station_lat, station_lon, ndvi, transform, crs)

    results.append({
        'STATION': row['STATION'],
        'NAME': station_name,
        'YEAR': year,
        'MEAN_NDVI': mean_ndvi
    })

# 将结果转换为 DataFrame
results_df = pd.DataFrame(results)

# 处理多个同一年的数据
results_df['SUFFIX'] = results_df.groupby(['STATION', 'YEAR']).cumcount() + 1
results_df['SUFFIX'] = results_df.apply(lambda row: f"-{row['SUFFIX']}" if row['SUFFIX'] > 1 else '', axis=1)
results_df['KEY'] = results_df['STATION'].astype(str) + results_df['YEAR'].astype(str) + results_df['SUFFIX']

# 保存结果
results_df.to_csv('D:\pyCharm\project/files\phenomena/ndvimean/results.csv', index=False)