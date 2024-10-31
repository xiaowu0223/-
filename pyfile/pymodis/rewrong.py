import os

from osgeo import gdal
from matplotlib import pyplot as plt
import numpy as np
from palettable.colorbrewer import diverging

def rewrong(inputfile, outputfile):
    # 打开文件
    datasets = gdal.Open(inputfile)

    # 打开数据（第一个波段
    ndvi = datasets.ReadAsArray().astype(np.float32)

    # 修改为NAN值
    t_data = ndvi
    t_data[np.where(t_data > 1)] = 1
    t_data[np.where(t_data < -1)] = -1
    t_data[np.where(t_data == -1)] = np.nan

    # NAN——>0
    nan_index = np.isnan(ndvi)
    ndvi[nan_index] = 0

    # ndvi = ndvi*10000
    # 创建tif
    tif_driver = gdal.GetDriverByName('GTiff')
    out_ds = tif_driver.Create(outputfile, datasets.RasterXSize, datasets.RasterYSize, 1,
                               gdal.GDT_Float32)
    # 设置投影坐标
    out_ds.SetProjection(datasets.GetProjection())
    out_ds.SetGeoTransform(datasets.GetGeoTransform())
    # 写入数据
    out_band = out_ds.GetRasterBand(1)
    out_band.WriteArray(ndvi)

    # t_data[np.where(t_data <= -0.3)] = np.nan
    # t_data[np.where(t_data == 0)] = np.nan

    # # 设置色带
    # # plt.imshow(t_data, vmin=0, vmax=1, cmap=diverging.Fall_7_r.mpl_colormap)
    # plt.imshow(t_data, cmap=diverging.RdYlGn_3.mpl_colormap)
    # # 添加色带
    # plt.colorbar()
    # # 用来正确显示中文
    # plt.rcParams['font.sans-serif'] = ['SimHei']
    # # 用来正确显示负号
    # plt.rcParams['axes.unicode_minus'] = False
    # # 添加标题
    # plt.title('2020年8月植被覆盖度(30m)')
    # plt.show()
    # plt.clf

if __name__ == '__main__':
    inputpath = r'D:\modisdata\MOD09GQ\re_6'
    outputpath = r'D:\modisdata\MOD09GQ\re_7'
    tifPaths = os.listdir(inputpath)  # 遍历整个文件夹下文件夹的名字  并返回一个列表
    inputFiles = []
    for path in tifPaths:
        print(path)
        rewrong(inputpath+'/'+path, outputpath+'/'+path)
