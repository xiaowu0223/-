# import os
# import pandas as pd
# import rasterio
# import numpy as np
# from pyproj import Transformer
#
# # 手动输入气象站的经纬度信息
# stations = [
#     {'STATION_ID': 'STA1', 'LATITUDE': 33.75, 'LONGITUDE': 99.65},
#     # 添加更多的气象站信息
# ]
#
# # 将气象站信息转换为DataFrame
# df = pd.DataFrame(stations)
#
# # 确保STATION_ID列是字符串类型
# df['STATION_ID'] = df['STATION_ID'].astype(str)
#
# # 定义像元大小（250m x 250m）
# pixel_size = 250  # 米
#
# # 定义5km x 5km范围内的像元数量
# num_pixels = 5000 // pixel_size  # 5000米 / 250米 = 20个像元
#
# # 初始化结果列表
# results = []
#
# # 遍历所有的NDVI图像
# input_folder = r'F:\modisdata\MOD09GQ\re_5\2013\ndviMVCten'
# output_folder = r'F:\modisdata\MOD09GQ\re_5\2013\test'
#
# # 确保输出文件夹存在
# os.makedirs(output_folder, exist_ok=True)
#
# for ndvi_file in os.listdir(input_folder):
#     if ndvi_file.endswith(".tif"):
#         print(f"处理文件: {ndvi_file}")  # 打印文件名以确认格式
#         with rasterio.open(os.path.join(input_folder, ndvi_file)) as src:
#             # 获取图像的地理变换矩阵
#             affine_transform = src.transform
#             width, height = src.width, src.height
#
#             # 获取图像的CRS
#             crs = src.crs
#
#             # 定义WGS84和Albers投影
#             transformer = Transformer.from_crs('epsg:4326', crs, always_xy=True)
#
#             # 提取日期信息
#             try:
#                 base_name = os.path.splitext(ndvi_file)[0]
#                 parts = base_name.split('_')
#                 if len(parts) != 3:
#                     raise ValueError("文件名格式不正确")
#
#                 year_month, start_day_end_day = parts[1], parts[2]
#                 year, month = map(int, year_month.split('-'))
#                 start_day, end_day = map(int, start_day_end_day.split('-'))
#                 date_range = f"{year}-{month:02d}-{start_day:02d}_{year}-{month:02d}-{end_day:02d}"
#             except (IndexError, ValueError) as e:
#                 print(f"警告: 文件名 {ndvi_file} 的日期格式不正确，跳过该文件。错误信息: {e}")
#                 continue
#
#             for index, station_row in df.iterrows():
#                 # 检查行数据类型
#                 if not isinstance(station_row, pd.Series):
#                     print(f"警告: 行 {index} 数据类型错误，跳过此行。")
#                     continue
#
#                 lat, lon = station_row['LATITUDE'], station_row['LONGITUDE']
#
#                 # 将经纬度转换为Albers投影下的坐标
#                 x, y = transformer.transform(lon, lat)
#
#                 # 检查投影转换后的坐标是否有效
#                 if np.isnan(x) or np.isnan(y):
#                     mean_ndvi = np.nan
#                     min_ndvi = np.nan
#                     max_ndvi = np.nan
#                 else:
#                     # 将投影坐标转换为像元坐标
#                     col, row = ~affine_transform * (x, y)
#
#                     # 确保像元坐标在图像范围内
#                     col_min = max(0, int(col - num_pixels // 2))
#                     col_max = min(width, int(col + num_pixels // 2))
#                     row_min = max(0, int(row - num_pixels // 2))
#                     row_max = min(height, int(row + num_pixels // 2))
#
#                     # 读取像元区域的数据
#                     window = ((row_min, row_max), (col_min, col_max))
#                     data = src.read(1, window=window)
#
#                     # 检查数据是否有效
#                     if data.size == 0 or np.all(np.isnan(data)):
#                         mean_ndvi = np.nan
#                         min_ndvi = np.nan
#                         max_ndvi = np.nan
#                     else:
#                         data[np.where(data > 1)] = 1
#                         data[np.where(data < -1)] = -1
#                         # 计算NDVI值的统计量
#                         mean_ndvi = np.nanmean(data)
#                         min_ndvi = np.nanmin(data)
#                         max_ndvi = np.nanmax(data)
#
#                         # 保存采样点的TIFF数据
#                         sample_file_name = f"{station_row['STATION_ID']}_{date_range}.tif"
#                         sample_file_path = os.path.join(output_folder, sample_file_name)
#
#                         # 创建新的TIFF文件
#                         with rasterio.open(
#                             sample_file_path,
#                             'w',
#                             driver='GTiff',
#                             height=data.shape[0],
#                             width=data.shape[1],
#                             count=1,
#                             dtype=data.dtype,
#                             crs=crs,
#                             transform=rasterio.Affine(pixel_size, 0, col_min * pixel_size, 0, -pixel_size, row_min * pixel_size)
#                         ) as dst:
#                             dst.write(data, 1)
#
#                 # 保存结果
#                 results.append({
#                     'STATION_ID': station_row['STATION_ID'],
#                     'LATITUDE': station_row['LATITUDE'],
#                     'LONGITUDE': station_row['LONGITUDE'],
#                     'DATE_RANGE': date_range,
#                     'MEAN_NDVI': mean_ndvi,
#                     'MIN_NDVI': min_ndvi,
#                     'MAX_NDVI': max_ndvi
#                 })
#
# # 将结果转换为DataFrame
# result_df = pd.DataFrame(results)
#
# # 保存结果到CSV文件
# output_file = r'F:\modisdata\MOD09GQ\re_5\2013\results.csv'
# result_df.to_csv(output_file, index=False)
#
# print("处理完成，结果已保存到指定文件。")

import os
import pandas as pd
import rasterio
import numpy as np
from pyproj import Transformer

# 手动输入气象站的经纬度信息
stations = [
    {'STATION_ID': 'STA1', 'LATITUDE': 33.75, 'LONGITUDE': 99.65},
    # 添加更多的气象站信息
]

# 将气象站信息转换为DataFrame
df = pd.DataFrame(stations)

# 确保STATION_ID列是字符串类型
df['STATION_ID'] = df['STATION_ID'].astype(str)

# 定义像元大小（250m x 250m）
pixel_size = 250  # 米

# 定义5km x 5km范围内的像元数量
num_pixels = 5000 // pixel_size  # 5000米 / 250米 = 20个像元

# 初始化结果列表
results = []

# 遍历所有的NDVI图像
input_folder = r'F:\modisdata\MOD09GQ\re_5\2013\ndviMVCten'
output_folder = r'F:\modisdata\MOD09GQ\re_5\2013\test'

# 确保输出文件夹存在
os.makedirs(output_folder, exist_ok=True)

for ndvi_file in os.listdir(input_folder):
    if ndvi_file.endswith(".tif"):
        print(f"处理文件: {ndvi_file}")  # 打印文件名以确认格式
        with rasterio.open(os.path.join(input_folder, ndvi_file)) as src:
            # 获取图像的地理变换矩阵
            affine_transform = src.transform
            width, height = src.width, src.height

            # 获取图像的CRS
            crs = src.crs

            # 定义WGS84和Albers投影
            transformer = Transformer.from_crs('epsg:4326', crs, always_xy=True)

            # 提取日期信息
            try:
                base_name = os.path.splitext(ndvi_file)[0]
                parts = base_name.split('_')
                if len(parts) != 3:
                    raise ValueError("文件名格式不正确")

                year_month, start_day_end_day = parts[1], parts[2]
                year, month = map(int, year_month.split('-'))
                start_day, end_day = map(int, start_day_end_day.split('-'))
                date_range = f"{year}-{month:02d}-{start_day:02d}_{year}-{month:02d}-{end_day:02d}"
            except (IndexError, ValueError) as e:
                print(f"警告: 文件名 {ndvi_file} 的日期格式不正确，跳过该文件。错误信息: {e}")
                continue

            for index, station_row in df.iterrows():
                # 检查行数据类型
                if not isinstance(station_row, pd.Series):
                    print(f"警告: 行 {index} 数据类型错误，跳过此行。")
                    continue

                lat, lon = station_row['LATITUDE'], station_row['LONGITUDE']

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
                        data[np.where(data > 1)] = 1
                        data[np.where(data < -1)] = -1
                        # 计算NDVI值的统计量
                        mean_ndvi = np.nanmean(data)
                        min_ndvi = np.nanmin(data)
                        max_ndvi = np.nanmax(data)

                        # 保存采样点的TIFF数据
                        sample_file_name = f"{station_row['STATION_ID']}_{date_range}.tif"
                        sample_file_path = os.path.join(output_folder, sample_file_name)

                        # 计算新的仿射变换矩阵
                        new_c = affine_transform.c + col_min * affine_transform.a
                        new_f = affine_transform.f + row_min * affine_transform.e
                        new_transform = rasterio.Affine(affine_transform.a, affine_transform.b, new_c,
                                                       affine_transform.d, affine_transform.e, new_f)

                        # 创建新的TIFF文件
                        with rasterio.open(
                            sample_file_path,
                            'w',
                            driver='GTiff',
                            height=data.shape[0],
                            width=data.shape[1],
                            count=1,
                            dtype=data.dtype,
                            crs=crs,
                            transform=new_transform
                        ) as dst:
                            dst.write(data, 1)

                # 保存结果
                results.append({
                    'STATION_ID': station_row['STATION_ID'],
                    'LATITUDE': station_row['LATITUDE'],
                    'LONGITUDE': station_row['LONGITUDE'],
                    'DATE_RANGE': date_range,
                    'MEAN_NDVI': mean_ndvi,
                    'MIN_NDVI': min_ndvi,
                    'MAX_NDVI': max_ndvi
                })

# 将结果转换为DataFrame
result_df = pd.DataFrame(results)

# 保存结果到CSV文件
output_file = r'F:\modisdata\MOD09GQ\re_5\2013\results.csv'
result_df.to_csv(output_file, index=False)

print("处理完成，结果已保存到指定文件。")
