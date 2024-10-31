import os
import numpy as np
import rasterio
from matplotlib import pyplot as plt
from osgeo import gdal, gdalconst
from palettable.colorbrewer import diverging
from rasterio.merge import merge


def ndvitif2fvcpng(inputFiles1, inputFiles2, outputpath):

    for i in range(len(inputFiles1)):

        datasets1 = gdal.Open(inputFiles1[i])
        t_data1 = datasets1.ReadAsArray().astype(np.float32)
        datasets2 = gdal.Open(inputFiles2[i])
        t_data2 = datasets2.ReadAsArray().astype(np.float32)

        t_data1[np.where(t_data1 == -1)] = np.nan
        t_data2[np.where(t_data2 == -1)] = np.nan
        nan_index = np.isnan(t_data1)
        t_data1[nan_index] = np.nan
        nan_index = np.isnan(t_data2)
        t_data2[nan_index] = np.nan
        fcmean = (t_data1+t_data2)/2

        outname = inputFiles1[i].split('/')[1].split('_')[0]
        print(outname)

        # plt.imshow(fcmean, cmap=diverging.RdYlGn_3.mpl_colormap)
        # # plt.imshow(t_data, cmap=diverging.RdYlGn_3.mpl_colormap)
        # # 添加色带
        # plt.colorbar()
        # # 用来正确显示中文
        # plt.rcParams['font.sans-serif'] = ['SimHei']
        # # 用来正确显示负号
        # plt.rcParams['axes.unicode_minus'] = False
        # # 添加标题
        # plt.title(outname)
        # # plt.savefig(outputpath+'/'+outname + '.png', dpi=600)
        # # plt.show()
        # plt.clf()
        # 创建tif
        nan_index = np.isnan(fcmean)
        fcmean[nan_index] = -1
        # fcmean[np.where(fcmean == 0)] = 0.0001
        tif_driver = gdal.GetDriverByName('GTiff')
        out_ds = tif_driver.Create(outputpath+'/'+outname+'.tif', datasets1.RasterXSize, datasets1.RasterYSize, 1,
                                   gdal.GDT_Float32)
        # 设置投影坐标
        out_ds.SetProjection(datasets1.GetProjection())
        out_ds.SetGeoTransform(datasets1.GetGeoTransform())
        # 写入数据
        out_band = out_ds.GetRasterBand(1)
        out_band.WriteArray(fcmean)

def fvc2fvcmeanlist(inputFiles):
    fcmeanList = []
    years = []
    for i in range(len(inputFiles)):
        years.append(int(inputFiles[i].split('/')[1].split('_')[0]))
        datasets = gdal.Open(inputFiles[i])
        t_data = datasets.ReadAsArray().astype(np.float32)

        fcmeanList.append(np.nanmean(t_data))

    print(fcmeanList)
    x = np.array(years)
    y = np.array(fcmeanList)
    z = np.polyfit(x, y, 1)
    p = np.poly1d(z)
    plt.plot(x, p(x)), 'r--'
    equation = f'y = {round(z[0], 5)}x + {round(z[1], 4)}'
    print(equation)
    plt.annotate(equation, (3, 8), fontsize=12)

    x_axis_data = years  # x
    y_axis_data = fcmeanList  # y

    plt.plot(x_axis_data, y_axis_data, 'o-', alpha=0.5, linewidth=1)  # 'bo-'表示蓝色实线，数据点实心原点标注
    ## plot中参数的含义分别是横轴值，纵轴值，线的形状（'s'方块,'o'实心圆点，'*'五角星   ...，颜色，透明度,线的宽度和标签 ，

    plt.xlabel('年份')  # x_label
    plt.ylabel('植被覆盖度平均值')  # y_label
    # x轴标签旋转
    plt.xticks(rotation=25)

    # 用来正确显示中文
    plt.rcParams['font.sans-serif'] = ['SimHei']
    # 用来正确显示负号
    plt.rcParams['axes.unicode_minus'] = False
    # 显示公式
    plt.rcParams['text.usetex'] = True
    # 添加标题
    # plt.title('')
    plt.show()


tifPath1 = r'D:\landsat\ndvi\rh_max\rh_landsat\max\fvc\7\2'  # 图像所在的文件夹
tifPaths = os.listdir(tifPath1)  # 遍历整个文件夹下文件夹的名字  并返回一个列表
inputFiles1 = []
for path in tifPaths:
    path = tifPath1+'/'+path
    inputFiles1.append(path)
tifPath2 = r'D:\landsat\ndvi\rh_max\rh_landsat\max\fvc\8\2'  # 图像所在的文件夹
tifPaths = os.listdir(tifPath2)  # 遍历整个文件夹下文件夹的名字  并返回一个列表
inputFiles2 = []
for path in tifPaths:
    path = tifPath2+'/'+path
    inputFiles2.append(path)
# 输出文件
outputpath = r'D:\landsat\ndvi\rh_max\rh_landsat\max\fvc\fvcmean'
# inputpath = r'D:\rh\modis\ori\14'

# fvc2fvcmeanlist(inputFiles)
ndvitif2fvcpng(inputFiles1, inputFiles2, outputpath)

