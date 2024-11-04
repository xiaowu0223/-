import os
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point, box
import rasterio
from rasterio.mask import mask
import pyproj
from shapely.ops import transform

# 读取Excel文件
excel_file = r'F:\data\pyfile\vegetation_cover\files\phenomena\2020.xlsx'
df = pd.read_excel(excel_file)

# 创建GeoDataFrame
gdf = gpd.GeoDataFrame(df, geometry=[Point(xy) for xy in zip(df['LONGITUDE'], df['LATITUDE'])])

# 定义投影
wgs84 = pyproj.CRS("EPSG:4326")  # WGS84
albers = pyproj.CRS(
    "+proj=aea +lat_1=29.5 +lat_2=45.5 +lat_0=37.5 +lon_0=-96 +x_0=0 +y_0=0 +ellps=GRS80 +datum=NAD83 +units=m +no_defs")

# 转换坐标系
gdf = gdf.set_crs(wgs84)
gdf = gdf.to_crs(albers)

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

# 计算96x96像元的边界
num_pixels = 96  # 像元数量
half_num_pixels = num_pixels // 2

# 计算平均NDVI值
results = []
with rasterio.open(ndvi_file_path) as src:
    for index, row in gdf.iterrows():
        center_x, center_y = row['geometry'].x, row['geometry'].y
        center_row, center_col = src.index(center_x, center_y)  # 获取中心像元的行和列索引

        # 计算边界索引
        min_row = max(center_row - half_num_pixels, 0)
        max_row = min(center_row + half_num_pixels, src.height - 1)
        min_col = max(center_col - half_num_pixels, 0)
        max_col = min(center_col + half_num_pixels, src.width - 1)

        # 创建一个矩形区域
        bbox = box(*src.xy(min_row, min_col), *src.xy(max_row, max_col))

        # 提取NDVI值
        try:
            out_image, out_transform = mask(src, [bbox], crop=True)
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

            # 保存裁剪后的NDVI图像
            output_tif_path = f'E:\\modisdata\\test\\re_5\\2020-07-01_{row["STATION"]}_ndvi_clip.tif'
            with rasterio.open(
                    output_tif_path,
                    'w',
                    driver='GTiff',
                    height=out_image.shape[1],
                    width=out_image.shape[2],
                    count=1,
                    dtype=out_image.dtype,
                    crs=src.crs,
                    transform=out_transform
            ) as dst:
                dst.write(out_image)

            print(f"裁剪后的NDVI图像已保存到 {output_tif_path}")
        except ValueError as e:
            print(f"错误: 站点 {row['STATION']} 的区域不在NDVI图像范围内, 错误信息: {e}")

# 将计算结果合并到原始DataFrame中
results_df = pd.DataFrame(results)
df = df.merge(results_df, on=['STATION', 'YEAR'], how='left')

# 保存结果到原始Excel文件
output_file_path = excel_file
df.to_excel(output_file_path, index=False)

print(f"处理完成，结果已保存到 {output_file_path}")