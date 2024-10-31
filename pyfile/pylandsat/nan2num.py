from osgeo import gdal
from matplotlib import pyplot as plt
import numpy as np
from palettable.colorbrewer import diverging

# 打开文件
datasets = gdal.Open(r"D:\rh\landsat\135036_20130804_ndvi_cut.tif")
# 打开ndvi数据（第一个波段
ndvi = datasets.ReadAsArray().astype(np.float32)
# print(ndvi)

# 修改NAN值
# ndvi[np.where(ndvi == -2)] = np.nan
# t_data[np.where(t_data == -1)] = np.nan

# NAN——>0
nan_index = np.isnan(ndvi)
ndvi[nan_index] = -2
# 创建tif
tif_driver = gdal.GetDriverByName('GTiff')
out_ds = tif_driver.Create(r'D:\rh\landsat\135036_20130804_ndvi_notnull.tif', datasets.RasterXSize, datasets.RasterYSize, 1, gdal.GDT_Float32)
# 设置投影坐标
out_ds.SetProjection(datasets.GetProjection())
out_ds.SetGeoTransform(datasets.GetGeoTransform())
# 写入数据
out_band = out_ds.GetRasterBand(1)
out_band.WriteArray(ndvi)

# t_data[np.where(t_data <= -0.3)] = np.nan
# t_data[np.where(t_data == 0)] = np.nan
# print(t_data)
# 设置色带
plt.imshow(ndvi, vmin=-1, vmax=1, cmap=diverging.RdYlGn_3.mpl_colormap)
# 添加色带
plt.colorbar()
# 用来正确显示中文
plt.rcParams['font.sans-serif'] = ['SimHei']
# 用来正确显示负号
plt.rcParams['axes.unicode_minus'] = False
# 添加标题
plt.title('2020年8月植被覆盖度(30m)')
plt.show()
