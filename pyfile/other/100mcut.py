import rasterio
from rasterio.transform import from_origin
from shapely.geometry import box
from pyproj import Transformer
import numpy as np
from rasterio import mask


def lat_lon_to_decimal(lat, lon):
    """将经纬度(度.分.秒)转换为十进制度"""
    lat_decimal = lat[0] + lat[1] / 60 + lat[2] / 3600
    lon_decimal = lon[0] + lon[1] / 60 + lon[2] / 3600
    return lat_decimal, lon_decimal


def get_bbox(center_lat, center_lon, size_m):
    """根据中心点和大小计算边界框"""
    # 投影转换
    transformer = Transformer.from_crs("epsg:4326", "epsg:3857", always_xy=True)
    center_x, center_y = transformer.transform(center_lon, center_lat)

    # 计算偏移
    lat_offset = size_m / 111000  # 近似纬度偏移
    lon_offset = size_m / (111000 * np.cos(np.radians(center_lat)))  # 近似经度偏移

    bottom_left = (center_lat - lat_offset*1.1, center_lon - lon_offset/6)
    top_right = (center_lat + lat_offset*1.1, center_lon + lon_offset/6)

    # 返回 bbox
    return bottom_left + top_right  # (南纬, 西经, 北纬, 东经)


def crop_raster(input_tif, output_tif, center_lat, center_lon, size_m):
    # 计算边界框
    bbox = get_bbox(center_lat, center_lon, size_m)
    print(f"Calculated bbox: {bbox}")

    # 读取遥感影像
    with rasterio.open(input_tif) as src:
        print(f"Raster bounds: {src.bounds}")
        print(f"Raster CRS: {src.crs}")

        # 创建掩模几何形状
        geom = box(*bbox)
        print(f"Mask geometry: {geom}")

        # 裁剪
        try:
            out_image, out_transform = rasterio.mask.mask(src, [geom], crop=True)
            out_meta = src.meta.copy()

            # 更新元数据
            out_meta.update({
                "driver": "GTiff",
                "height": out_image.shape[1],
                "width": out_image.shape[2],
                "transform": out_transform
            })

            # 保存裁剪后的影像
            with rasterio.open(output_tif, "w", **out_meta) as dest:
                dest.write(out_image)
            print("Raster cropped and saved successfully.")
        except ValueError as e:
            print(f"Error: {e}")


# 输入经纬度（度、分、秒）
# center_lon = (34, 40, 38)  # 纬度1
# center_lat = (98, 46, 50)  # 经度1
# center_lon = (34, 10, 5)  # 纬度2
# center_lat = (97, 45, 23)  # 经度2
# center_lon = (34, 32, 47)  # 纬度3
# center_lat = (98, 13, 23)  # 经度3
center_lat = (97, 48, 3)  # 经度4
center_lon = (35, 8, 23)  # 纬度4
# center_lon = (35, 2, 29)  # 纬度5
# center_lat = (97, 25, 6)  # 经度5
# center_lon = (35, 2, 34)  # 纬度6
# center_lat = (98, 38, 59)  # 经度6
# center_lon = (34, 50,  16)  # 纬度7
# center_lat = (99, 0, 6)  # 经度7
# center_lon = (35, 15, 19)  # 纬度8
# center_lat = (98, 49, 47)  # 经度8

# 输入和输出的TIF文件路径
input_tif = r'E:\test\100mcut\WGSrgb\2019fvcWGS.tif'  # 你的输入TIF文件
output_tif = 'E:/test/100mcut\point/fvc/point4.tif'  # 输出裁剪后的TIF文件

# 转换为十进制度
lat_decimal, lon_decimal = lat_lon_to_decimal(center_lat, center_lon)

# 裁剪遥感图片
crop_raster(input_tif, output_tif, lat_decimal, lon_decimal, 50)
