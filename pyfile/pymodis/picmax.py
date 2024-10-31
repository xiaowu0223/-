import os

import numpy as np
import rasterio
from matplotlib import pyplot as plt
from osgeo import gdal, gdalconst
from palettable.colorbrewer import diverging
from rasterio.merge import merge

tifPath = r'D:\modisdata\MOD09GQ\re_9\1'  # 待合成的图像所在的文件夹
tifPaths = os.listdir(tifPath)  # 遍历整个文件夹下文件夹的名字  并返回一个列表
inputFiles = []
inputProj = None
for path in tifPaths:
    path = tifPath+'/'+path
    inputFiles.append(path)
print(inputFiles)

# 输出文件名
output_file = r"D:\modisdata\MOD09GQ\re_9\2020_7_GQ.tif"
# output_file = inputFiles[0]
first_datasets = gdal.Open(inputFiles[0])
band = rasterio.open(inputFiles[0])
first_data = first_datasets.ReadAsArray().astype(np.float32)
max_data = first_data
nan_index = np.isnan(first_data)
first_data[nan_index] = -1
# first_data[np.where(first_data == 0)] = -1
for i in range(len(inputFiles)):
    product_path = inputFiles[i]
    img_path = product_path
    img = rasterio.open(img_path)
    # img_data = img.read(1).astype('float64')
    datasets = gdal.Open(inputFiles[i])
    img_data = datasets.GetRasterBand(1).ReadAsArray().astype(np.float32)

    # NAN——>0
    nan_index = np.isnan(img_data)
    img_data[nan_index] = -1
    # img_data[np.where(img_data == 0)] = -1

    # 最大值合成
    max_data = np.maximum(max_data, img_data)
    print("最小值：", np.min(max_data))
    print("最大值：", np.max(max_data))

max_data[np.where(max_data < -1)] = -1
max_data[np.where(max_data > 1)] = 1
# # max_data[np.where(max_data == -2)] = np.nan
# plt.imshow(max_data, cmap=diverging.RdYlGn_3.mpl_colormap)
# # 添加色带
# plt.colorbar()
# # 用来正确显示中文
# plt.rcParams['font.sans-serif'] = ['SimHei']
# # 用来正确显示负号
# plt.rcParams['axes.unicode_minus'] = False
# # 添加标题
# plt.title('植被覆盖度(30m)')
# # plt.savefig('F:/data/高分/maduo/gaofen_maduo.png', dpi=350)
# plt.show()
# plt.clf

# 创建tif
tif_driver = gdal.GetDriverByName('GTiff')
out_ds = tif_driver.Create(output_file, first_datasets.RasterXSize, first_datasets.RasterYSize, 1, gdal.GDT_Float32)
# 设置投影坐标
out_ds.SetProjection(first_datasets.GetProjection())
out_ds.SetGeoTransform(first_datasets.GetGeoTransform())
# 写入数据
out_band = out_ds.GetRasterBand(1)
out_band.WriteArray(max_data)




