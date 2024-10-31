import numpy as np
from matplotlib import pyplot as plt
from osgeo import gdal
from scipy import stats
import rasterio
from palettable.colorbrewer import diverging

ndvi_data = []
for i in range(13, 24):  # 假设有11张图像，文件名类似 ndvi_01.tif 到 ndvi_11.tif
    file_path = f'F:\data\modis\max\mouth\q1/7/fvc/20{i:02d}-07max.tif'  # 根据实际文件名调整
    with rasterio.open(file_path) as src:
        ndvi = src.read(1)  # 读取第一个波段（通常是NDVI数据）
        print('load:'+file_path)
        ndvi_data.append(ndvi)

# 准备时间点数组
time_points = np.arange(1, 12)  # 假设数据从第1到第11个时间点

# 初始化一个数组来存储每个像素的slope值
slope_data = np.zeros_like(ndvi_data[0], dtype=np.float64)
print(slope_data.shape)

# 对每个像素点进行slope计算
for i in range(slope_data.shape[0]):
    print(i)
    for j in range(slope_data.shape[1]):
        ndvi_values = np.array([ndvi[i, j] for ndvi in ndvi_data])
        slope_data[i, j] = stats.linregress(time_points, ndvi_values).slope

inputfile = 'F:\data\modis\max\mouth\q1/7/fvc/2013-07max.tif'
outputfile = 'D:/rusult/slope/7/slope_7_modis.tif'
datasets = gdal.Open(inputfile)
# # 设置色带
# # plt.imshow(t_data, vmin=0, vmax=1, cmap=diverging.Fall_7_r.mpl_colormap)
# plt.imshow(slope_data, cmap=diverging.RdYlGn_3.mpl_colormap)
# # 添加色带
# plt.colorbar()
# # 用来正确显示中文
# plt.rcParams['font.sans-serif'] = ['SimHei']
# # 用来正确显示负号
# plt.rcParams['axes.unicode_minus'] = False
# # 添加标题
# plt.title('2020年8月植被覆盖度(30m)')
# # plt.savefig('D:/landsat/ndvi/max/fvc/max_ori_png/2008_ndvimax_fvc.png', dpi=600)
# plt.show()
# plt.clf()

# 创建tif
tif_driver = gdal.GetDriverByName('GTiff')
out_ds = tif_driver.Create(outputfile, datasets.RasterXSize, datasets.RasterYSize, 1,
                           gdal.GDT_Float32)
# 设置投影坐标
out_ds.SetProjection(datasets.GetProjection())
out_ds.SetGeoTransform(datasets.GetGeoTransform())
# 写入数据
out_band = out_ds.GetRasterBand(1)
out_band.WriteArray(slope_data)
