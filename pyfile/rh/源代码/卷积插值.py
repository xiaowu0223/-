import numpy as np
import cv2
from osgeo import gdal
def conv_interp(input_file, output_file, kernel_size=(3, 3), kernel_weight=[1/16, 1/8, 1/4, 1/8, 1/16]):
    """
    对MODIS图像进行卷积插值

    Args:
        input_file (str): 输入文件名
        output_file (str): 输出文件名
        kernel_size (tuple): 卷积核大小，默认为(3, 3)
        kernel_weight (list): 卷积核权重，默认为[1/16, 1/8, 1/4, 1/8, 1/16]

    Returns:
        ndarray: 处理后的图像数据
    """
    # 读取MODIS图像
    modis = gdal.Open(input_file)

    # 获取图像信息
    width = modis.RasterXSize
    height = modis.RasterYSize
    channels = modis.RasterCount

    # 读取图像数据
    data = np.zeros((height, width, channels), dtype=np.float32)
    for i in range(channels):
        band = modis.GetRasterBand(i+1)
        data[...,i] = band.ReadAsArray
        #并将数据类型转换为float32类型。
    # 定义卷积核
    kernel = np.zeros(kernel_size)
    mid_point = (kernel_size[0] - 1) // 2
    for i in range(kernel_size[0]):
        for j in range(kernel_size[1]):
            kernel[i][j] = kernel_weight[i*kernel_size[1]+j]
    kernel[mid_point][mid_point] *= 2
    kernel /= np.sum(kernel)

    # 对每个波段进行卷积插值
    for i in range(channels):
        # 进行卷积插值
        data[...,i] = cv2.filter2D(data[...,i], -1, kernel)

        # 将数据类型转换为uint16类型
        data[...,i] = data[...,i].astype(np.uint16)

    # 创建输出图像
    driver = gdal.GetDriverByName('GTiff')
    out = driver.Create(output_file, width, height, channels, gdal.GDT_UInt16)

    # 将数据写入输出图像
    for i in range(channels):
        out.GetRasterBand(i+1).WriteArray(data[...,i])

    # 设置仿射变换参数和投影信息
    out.SetGeoTransform(modis.GetGeoTransform())
    out.SetProjection(modis.GetProjection())

    # 关闭文件
    modis = None
    out = None

    # 返回处理后的图像数据
    return data

input_file = 'input.tif'
output_file = 'output.tif'
kernel_size = (3, 3)
kernel_weight = [1/16, 1/8, 1/4, 1/8, 1/16]

data = conv_interp(input_file, output_file, kernel_size, kernel_weight)