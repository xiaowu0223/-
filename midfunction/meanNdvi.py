import os

import pandas as pd
import geopandas as gpd
from shapely.geometry import Point, box
import rasterio
from rasterio.mask import mask
import pyproj
from shapely.ops import transform

excel_file = r'F:\data\pyfile\vegetation_cover\files\phenomena\2020.xlsx'
# 读取Excel文件
df = pd.read_excel(excel_file)

# 创建GeoDataFrame
gdf = gpd.GeoDataFrame(df, geometry=[Point(xy) for xy in zip(df['LONGITUDE'], df['LATITUDE'])])

# 定义投影
wgs84 = pyproj.CRS("EPSG:4326")  # WGS84
albers = pyproj.CRS("+proj=aea +lat_1=29.5 +lat_2=45.5 +lat_0=37.5 +lon_0=-96 +x_0=0 +y_0=0 +ellps=GRS80 +datum=NAD83 +units=m +no_defs")

# 转换坐标系
gdf = gdf.set_crs(wgs84)
gdf = gdf.to_crs(albers)

# 创建缓冲区
buffer_distance = 4000  # 米
gdf['geometry'] = gdf.geometry.buffer(buffer_distance)

# 检查NDVI图像路径
ndvi_file_path = r'E:\modisdata\test\re_5\2020-07-01_ndvi.tif'  # 替换为实际的NDVI文件路径
if not os.path.exists(ndvi_file_path):
    print(f"错误: 文件 {ndvi_file_path} 不存在")
    exit(1)

# 检查坐标系是否匹配
with rasterio.open(ndvi_file_path) as src:
    ndvi_crs = src.crs
    print(f"NDVI图像的坐标系: {ndvi_crs}")

print(f"站点的坐标系: {albers}")

if ndvi_crs != albers:
    transformer = pyproj.Transformer.from_crs(albers, ndvi_crs, always_xy=True)
    gdf['geometry'] = gdf['geometry'].apply(lambda x: transform(transformer.transform, x))

# 检查缓冲区是否在NDVI图像范围内
with rasterio.open(ndvi_file_path) as src:
    ndvi_bounds = src.bounds
    print(f"NDVI图像的边界: {ndvi_bounds}")

for index, row in gdf.iterrows():
    buffer_bounds = row['geometry'].bounds
    print(f"站点 {row['STATION']} 的缓冲区边界: {buffer_bounds}")
    buffer_box = box(*row['geometry'].bounds)
    if not buffer_box.intersects(box(*ndvi_bounds)):
        print(f"警告: 站点 {row['STATION']} 的缓冲区不在NDVI图像范围内")

# 计算平均NDVI值
results = []
with rasterio.open(ndvi_file_path) as src:
    for index, row in gdf.iterrows():
        geom = [row['geometry']]
        try:
            out_image, out_transform = mask(src, geom, crop=True)
            ndvi_values = out_image[0].flatten()
            valid_ndvi_values = ndvi_values[ndvi_values != src.nodata]  # 排除无效值
            if len(valid_ndvi_values) > 0:
                mean_ndvi = valid_ndvi_values.mean()
            else:
                mean_ndvi = None  # 如果没有有效值，可以设置为None或其他值
            results.append({
                'STATION': row['STATION'],
                'YEAR': row['YEAR'],
                'ndvi': mean_ndvi
            })
        except ValueError as e:
            print(f"错误: 站点 {row['STATION']} 的缓冲区不在NDVI图像范围内, 错误信息: {e}")

# 将计算结果合并到原始DataFrame中
results_df = pd.DataFrame(results)
df = df.merge(results_df, on=['STATION', 'YEAR'], how='left')

# 保存结果到原始Excel文件
output_file_path = excel_file
df.to_excel(output_file_path, index=False)

print(f"处理完成，结果已保存到 {output_file_path}")