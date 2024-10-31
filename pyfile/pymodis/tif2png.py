import os
import numpy as np
import rasterio
from matplotlib import pyplot as plt
from osgeo import gdal, gdalconst
from palettable.colorbrewer import diverging
from rasterio.merge import merge

tifPath = r'D:\landsat\ndvi\max\7\tif'  # 图像所在的文件夹
tifPaths = os.listdir(tifPath)  # 遍历整个文件夹下文件夹的名字  并返回一个列表
inputFiles = []
for path in tifPaths:
    path = tifPath+'/'+path
    inputFiles.append(path)

# 输出文件
outputpath = r'D:\landsat\ndvi\max\7\png'
# inputpath = r'D:\rh\modis\ori\14'

for i in range(len(inputFiles)):
    datasets = gdal.Open(inputFiles[i])
    t_data = datasets.ReadAsArray().astype(np.float32)
    # nan_index = np.isnan(t_data)
    # t_data[nan_index] = -2
    # t_data[np.where(t_data == 0)] = np.nan
    t_data[np.where(t_data <= -1)] = -1
    t_data[np.where(t_data >= 1)] = 1

    print(inputFiles[i].split('/'))
    outname = inputFiles[i].split('/')[1].split('.')[0]
    t_data[np.where(t_data == -1)] = np.nan
    # 获取最接近5%和95%对应的NDVI值
    ndvimin, ndvimax = np.nanpercentile(t_data, [5, 95], method='nearest')
    print(ndvimin, ndvimax)
    t_data[np.where(t_data < ndvimin)] = 0
    t_data[np.where(t_data > ndvimax)] = 1
    # 计算植被覆盖度
    fc = (t_data - ndvimin) / (ndvimax + ndvimin)
    # fc[np.where(fc > 1)] = 1
    # fc[np.where(fc < 0)] = 0
    #
    # fc[np.where(fc > 0.6)] = 5
    # fc[np.where(fc <= 0.05)] = 1
    # fc[np.where(fc <= 0.15)] = 2
    # fc[np.where(fc <= 0.3)] = 3
    # fc[np.where(fc <= 0.6)] = 4


    # 创建tif
    tif_driver = gdal.GetDriverByName('GTiff')
    out_ds = tif_driver.Create('D:/landsat/ndvi/max/7/fvctif/'+outname+'.tif', datasets.RasterXSize, datasets.RasterYSize, 1, gdal.GDT_Float32)
    # 设置投影坐标
    out_ds.SetProjection(datasets.GetProjection())
    out_ds.SetGeoTransform(datasets.GetGeoTransform())
    # 写入数据
    out_band = out_ds.GetRasterBand(1)
    out_band.WriteArray(fc)
    plt.imshow(fc, vmax=1, vmin=0, cmap=diverging.RdYlGn_3.mpl_colormap)
    # 添加色带
    plt.colorbar()
    # 用来正确显示中文
    plt.rcParams['font.sans-serif'] = ['SimHei']
    # 用来正确显示负号
    plt.rcParams['axes.unicode_minus'] = False
    # 添加标题
    plt.title(outname)
    plt.savefig(outputpath+'/'+outname + '.png', dpi=600)
    # plt.show()
    plt.clf()

