import pandas as pd
import rasterio
import numpy as np
import matplotlib.pyplot as plt
from scipy.spatial.distance import cdist
import geopandas as gpd

# 读取 Excel 文件
df = pd.read_excel(r'F:\data\pyfile\vegetation_cover\files\2023.xlsx')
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
# 使用 .xy 属性来获取坐标
converted_locations = gdf_utm.geometry.apply(lambda geom: (geom.xy[1][0], geom.xy[0][0]))

# 将 Series 转换为 NumPy 数组
converted_locations = np.array(list(converted_locations))


# 获取观测站的高程数据
def get_elevations_from_tif(locations, elevation_data, transform):
    elevations = []
    for lat, lon in locations:
        col, row = ~transform * (lon, lat)
        col = int(col)
        row = int(row)
        if 0 <= row < elevation_data.shape[0] and 0 <= col < elevation_data.shape[1]:
            elevation = elevation_data[row, col]
        else:
            elevation = np.nan  # 如果位置超出范围，设置为 NaN
        elevations.append(elevation)
    return np.array(elevations)


elevations = get_elevations_from_tif(converted_locations, elevation_data, elevation_transform)

# 打印检查数据
print("NaN values in temperatures:", np.isnan(temperatures).sum())
print("NaN values in elevations:", np.isnan(elevations).sum())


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


# 定义 PRISM 插值函数
def prism_interpolation(locations, temperatures, elevations, grid_points, grid_elevations, power=2):
    # 筛选有效观测站
    valid_locations = ~np.isnan(elevations)
    locations = locations[valid_locations]
    temperatures = temperatures[valid_locations]
    elevations = elevations[valid_locations]

    # 计算观测站与目标网格点之间的距离
    distances = cdist(locations, grid_points, metric='euclidean')

    # 打印检查距离
    print("NaN values in distances:", np.isnan(distances).sum())

    # 计算加权因子
    weights = 1 / (distances ** power)
    weights /= np.sum(weights, axis=1, keepdims=True)

    # 打印检查权重
    print("NaN values in weights:", np.isnan(weights).sum())

    # 调整 elevations 的形状以便进行广播
    elevations = elevations[:, np.newaxis]  # (n, 1)

    # 调整 grid_elevations 的形状以便进行广播
    grid_elevations = grid_elevations[np.newaxis, :]  # (1, m)

    # 计算观测站与目标网格点之间的高程差异
    elevation_differences = np.abs(elevations - grid_elevations)  # (n, m)

    # 打印检查高程差异
    print("NaN values in elevation_differences:", np.isnan(elevation_differences).sum())
    # 计算高程影响的权重矩阵
    epsilon = np.finfo(float).eps  # 机器精度的最小正值
    elevation_weights = 1 / (1 + elevation_differences + epsilon)  # (n, m)

    # 计算最终权重
    final_weights = weights * elevation_weights

    # 确保没有 NaN 或者 -inf 值
    assert not np.any(np.isnan(final_weights)), "There are NaN values in final_weights."
    assert not np.any(np.isinf(final_weights)), "There are inf values in final_weights."

    # # 计算高程影响的权重矩阵
    # elevation_weights = 1 / (1 + elevation_differences)  # (n, m)

    # 打印检查高程权重
    print("NaN values in elevation_weights:", np.isnan(elevation_weights).sum())

    # 确保 elevation_weights 的形状与 weights 相同
    assert elevation_weights.shape == weights.shape, "Shapes of elevation_weights and weights must match."

    # 考虑高程的影响
    final_weights = weights * elevation_weights

    # 打印检查最终权重
    print("NaN values in final weights:", np.isnan(final_weights).sum())

    # 插值
    interpolated_temperatures = np.sum(final_weights * temperatures[:, np.newaxis], axis=0)

    # 打印检查插值结果
    print("NaN values in interpolated_temperatures:", np.isnan(interpolated_temperatures).sum())

    return interpolated_temperatures


from sklearn.linear_model import LinearRegression


# 新增的函数用于计算每个网格点的线性关系并应用
def calculate_and_apply_linear_relationships(locations, temperatures, elevations, grid_points, grid_elevations):
    # 初始化空数组来存储每个网格点的线性关系系数
    linear_relationships = np.zeros((len(grid_points), 2))

    # 计算每个网格点的线性关系
    for idx, point in enumerate(grid_points):
        # 计算所有观测站与网格点的距离
        distances = np.linalg.norm(locations - point, axis=1)

        # 根据距离筛选出最近的观测站（例如前5个）
        closest_indices = np.argsort(distances)[:5]

        # 使用这些站点的数据来估计线性关系
        if len(closest_indices) > 0:
            X = elevations[closest_indices].reshape(-1, 1)
            y = temperatures[closest_indices]
            model = LinearRegression().fit(X, y)
            linear_relationships[idx] = [model.coef_[0], model.intercept_]
        else:
            # 如果没有邻近站点，则设置为0或其它默认值
            linear_relationships[idx] = [0, 0]

    # 使用线性关系来估算每个网格点的温度
    estimated_temperatures = grid_elevations * linear_relationships[:, 0] + linear_relationships[:, 1]

    return estimated_temperatures


# 修改后的插值函数，允许传入线性关系系数
def modified_prism_interpolation(locations, temperatures, elevations, grid_points, grid_elevations, power=2,
                                 relationships=None):
    if relationships is None:
        relationships = calculate_and_apply_linear_relationships(locations, temperatures, elevations, grid_points,
                                                                 grid_elevations)

    # 假设 relationships 包含了每个网格点的线性关系系数
    estimated_temperatures = grid_elevations * relationships[:, 0] + relationships[:, 1]

    return estimated_temperatures

# 进行插值
interpolated_temperatures = prism_interpolation(converted_locations, temperatures, elevations, grid_points,
                                                grid_elevations)

# 重塑插值结果为与高程数据相同的形状
reshaped_temperatures= interpolated_temperatures.reshape(elevation_data.shape)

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