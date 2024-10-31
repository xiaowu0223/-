import pandas as pd
import rasterio
import numpy as np
import matplotlib.pyplot as plt
from scipy.spatial.distance import cdist
import geopandas as gpd

# 读取 Excel 文件
df = pd.read_excel(r'F:\data\pyfile\vegetation_cover\files\2020.xlsx')
locations = df[['latitude', 'longitude']].values
temperatures = df['temperature'].values

# 创建 GeoDataFrame
geometry = gpd.points_from_xy(df['longitude'], df['latitude'])
gdf = gpd.GeoDataFrame(df, geometry=geometry, crs="EPSG:4326")  # WGS84


# 读取高程 TIFF 文件
def read_tif(file_path):
    with rasterio.open(file_path) as src:
        data = src.read(1)  # 读取第一个波段
        transform = src.transform
        crs = src.crs
        return data, transform, crs


elevation_data, elevation_transform, elevation_crs = read_tif(r'F:\data\pyfile/vegetation_cover/files/maduo_dem.tif')

# 转换气温数据的坐标系到DEM的坐标系
gdf_utm = gdf.to_crs(elevation_crs)

# 提取转换后的坐标
converted_locations = gdf_utm.geometry.apply(lambda geom: (geom.y, geom.x))  # (y, x) 而不是 (lat, lon)
converted_locations = np.array(list(converted_locations))

# 打印检查数据
print("NaN values in temperatures:", np.isnan(temperatures).sum())


# 生成目标网格点及其高程数据
def generate_grid_points(elevation_data, transform, cell_size=0.1):
    rows, cols = elevation_data.shape
    lats = np.linspace(transform.f, transform.f + (rows - 1) * transform.e, rows)
    lons = np.linspace(transform.c, transform.c + (cols - 1) * transform.a, cols)
    grid_points = [(lat, lon) for lat in lats for lon in lons]
    grid_elevations = elevation_data.flatten()
    return np.array(grid_points), grid_elevations


grid_points, grid_elevations = generate_grid_points(elevation_data, elevation_transform)

# 打印检查网格点和网格高程
print("NaN values in grid_elevations:", np.isnan(grid_elevations).sum())


# 定义 IDW 插值函数
def idw_interpolation(locations, temperatures, grid_points, power=2):
    # 筛选有效观测站
    valid_locations = ~np.isnan(temperatures)
    locations = locations[valid_locations]
    temperatures = temperatures[valid_locations]

    # 计算加权因子
    distances = cdist(locations, grid_points, metric='euclidean')
    weights = 1 / (distances ** power)
    weights = np.clip(weights, a_min=1e-10, a_max=None)  # 确保权重的最小值为 1e-10

    # 计算综合权重系数
    total_weight = np.sum(weights)
    combined_weights = weights / total_weight

    # 计算地形高程的平均值和插值结果的平均值
    avg_height = np.average(grid_points[:, :2], weights=combined_weights, axis=0)
    avg_temp = np.average(temperatures, weights=combined_weights)

    # 计算方程系数
    numerator = np.sum(combined_weights * (grid_points[:, :2] - avg_height) * (temperatures - avg_temp))
    denominator = np.sum((combined_weights * (grid_points[:, :2] - avg_height)**2))
    beta_1 = numerator / denominator if denominator != 0 else 0
    beta_2 = avg_temp - beta_1 * avg_height[1]

    # 插值
    interpolated_temperatures = beta_1 * grid_points[:, 1] + beta_2

    # 重塑插值结果为与高程数据相同的形状
    reshaped_temperatures = interpolated_temperatures.reshape(elevation_data.shape)

    return reshaped_temperatures


# 进行插值
interpolated_temperatures = idw_interpolation(converted_locations, temperatures, grid_points, power=2)

# 重塑插值结果为与高程数据相同的形状
reshaped_temperatures = interpolated_temperatures.reshape(elevation_data.shape)

# 四舍五入到小数点后四位
reshaped_temperatures_rounded = np.round(reshaped_temperatures, decimals=4)

# 检查数据是否有 NaN 值
print("NaN values in reshaped_temperatures:", np.isnan(reshaped_temperatures_rounded).sum())

# 检查数据范围
print("Min temperature:", np.nanmin(reshaped_temperatures_rounded))
print("Max temperature:", np.nanmax(reshaped_temperatures_rounded))

# 检查数据类型
print("Data type:", reshaped_temperatures_rounded.dtype)

# 计算颜色映射的范围
vmin = np.nanpercentile(reshaped_temperatures_rounded, 1)
vmax = np.nanpercentile(reshaped_temperatures_rounded, 99)

# 绘制插值结果
plt.figure(figsize=(10, 8))
plt.imshow(reshaped_temperatures_rounded,
           extent=[elevation_transform.c, elevation_transform.c + elevation_transform.a * elevation_data.shape[1],
                   elevation_transform.f + elevation_transform.e * elevation_data.shape[0], elevation_transform.f],
           cmap='coolwarm', origin='upper', vmin=vmin, vmax=vmax)
plt.colorbar(label='Temperature')
plt.xlabel('Eastings')
plt.ylabel('Northings')
plt.title('Interpolated Temperature Map')
plt.show()


# 将插值结果保存为 TIFF 文件
def save_tif(data, transform, crs, output_file):
    with rasterio.open(
            output_file,
            'w',
            driver='GTiff',
            height=data.shape[0],
            width=data.shape[1],
            count=1,
            dtype=data.dtype,
            crs=crs,
            transform=transform
    ) as dst:
        dst.write(data, 1)


save_tif(reshaped_temperatures_rounded, elevation_transform, crs=elevation_crs,
         output_file='interpolated_temperature.tif')