import os
import pandas as pd
import rasterio
import numpy as np
from pyproj import Transformer

# 手动输入气象站的经纬度信息
stations = [
    {'STATION_ID': 'STA1', 'LATITUDE': 34.9166666, 'LONGITUDE': 98.2166666},
    # 添加更多的气象站信息
]

# 将气象站信息转换为DataFrame
df = pd.DataFrame(stations)

# 定义像元大小（250m x 250m）
pixel_size = 250  # 米

# 定义5km x 5km范围内的像元数量
num_pixels = 5000 // pixel_size  # 5000米 / 250米 = 20个像元

# 初始化结果字典
results = {index: {'STATION_ID': row['STATION_ID'], 'LATITUDE': row['LATITUDE'], 'LONGITUDE': row['LONGITUDE']} for index, row in df.iterrows()}

# 遍历所有的NDVI图像
input_folder = r'F:\modisdata\MOD09GQ\re_5\ndviMVCten'

for ndvi_file in os.listdir(input_folder):
    if ndvi_file.endswith(".tif"):
        with rasterio.open(os.path.join(input_folder, ndvi_file)) as src:
            # 获取图像的地理变换矩阵
            affine_transform = src.transform
            width, height = src.width, src.height

            # 获取图像的CRS
            crs = src.crs

            # 定义WGS84和Albers投影
            transformer = Transformer.from_crs('epsg:4326', crs, always_xy=True)

            for index, row in df.iterrows():
                lat, lon = row['LATITUDE'], row['LONGITUDE']

                # 将经纬度转换为Albers投影下的坐标
                x, y = transformer.transform(lon, lat)

                # 检查投影转换后的坐标是否有效
                if np.isnan(x) or np.isnan(y):
                    mean_ndvi = np.nan
                    min_ndvi = np.nan
                    max_ndvi = np.nan
                else:
                    # 将投影坐标转换为像元坐标
                    col, row = ~affine_transform * (x, y)

                    # 确保像元坐标在图像范围内
                    col_min = max(0, int(col - num_pixels // 2))
                    col_max = min(width, int(col + num_pixels // 2))
                    row_min = max(0, int(row - num_pixels // 2))
                    row_max = min(height, int(row + num_pixels // 2))

                    # 读取像元区域的数据
                    window = ((row_min, row_max), (col_min, col_max))
                    data = src.read(1, window=window)

                    # 检查数据是否有效
                    if data.size == 0 or np.all(np.isnan(data)):
                        mean_ndvi = np.nan
                        min_ndvi = np.nan
                        max_ndvi = np.nan
                    else:
                        # 计算NDVI值的统计量
                        mean_ndvi = np.nanmean(data)
                        min_ndvi = np.nanmin(data)
                        max_ndvi = np.nanmax(data)

                # 保存结果
                results[index][f'MEAN_NDVI_{os.path.splitext(ndvi_file)[0]}'] = mean_ndvi
                results[index][f'MIN_NDVI_{os.path.splitext(ndvi_file)[0]}'] = min_ndvi
                results[index][f'MAX_NDVI_{os.path.splitext(ndvi_file)[0]}'] = max_ndvi

# 将结果转换为DataFrame
result_df = pd.DataFrame.from_dict(results, orient='index')

# 保存结果到CSV文件
output_file = r'F:\modisdata\MOD09GQ\re_5\results.csv'
result_df.to_csv(output_file, index=False)

print("处理完成，结果已保存到指定文件。")