import os
import numpy as np
import rasterio
from matplotlib import pyplot as plt
from osgeo import gdal, gdalconst
from palettable.colorbrewer import diverging
from rasterio.merge import merge


def ndvitif2fvcpng(inputFiles,outputpath):
    for i in range(len(inputFiles)):
        datasets = gdal.Open(inputFiles[i])
        t_data = datasets.ReadAsArray().astype(np.float32)

        # t_data[np.where(t_data == -2)] = np.nan
        t_data[np.where(t_data >= 1)] = 1
        t_data[np.where(t_data <= -1)] = np.nan

        print(inputFiles[i])
        outname = inputFiles[i].split('/')[1].split('.')[0]
        # outname = inputFiles[i].split('/')[1]
        # 获取最接近5%和95%对应的NDVI值
        ndvimin, ndvimax = np.nanpercentile(t_data, [5, 95], method='nearest')
        print(ndvimin, ndvimax)
        t_data[np.where(t_data < ndvimin)] = -1
        t_data[np.where(t_data > ndvimax)] = 1
        # 计算植被覆盖度
        fc = (t_data - ndvimin) / (ndvimax - ndvimin)
        fc[np.where(fc > 1)] = 1
        fc[np.where(fc < 0)] = 0
        # plt.imshow(fc, cmap=diverging.RdYlGn_3.mpl_colormap)
        # # plt.imshow(t_data, cmap=diverging.RdYlGn_3.mpl_colormap)
        # # 添加色带
        # plt.colorbar()
        # # 用来正确显示中文
        # plt.rcParams['font.sans-serif'] = ['SimHei']
        # # 用来正确显示负号
        # plt.rcParams['axes.unicode_minus'] = False
        # # 添加标题
        # plt.title(outname)
        # # plt.savefig('D:\modisdata\MOD09GQ/re_8/'+outname + '_fvc.png', dpi=600)
        # # plt.show()
        # plt.clf()
        # # 创建tif
        nan_index = np.isnan(fc)
        fc[nan_index] = -1
        # fc[np.where(fc == 0)] = 0.0001
        tif_driver = gdal.GetDriverByName('GTiff')
        out_ds = tif_driver.Create(outputpath+'/'+outname+'.tif', datasets.RasterXSize, datasets.RasterYSize, 1,
                                   gdal.GDT_Float32)
        # 设置投影坐标
        out_ds.SetProjection(datasets.GetProjection())
        out_ds.SetGeoTransform(datasets.GetGeoTransform())
        # 写入数据
        out_band = out_ds.GetRasterBand(1)
        out_band.WriteArray(fc)

def fvc2fvcmeanlist(inputFiles):
    fcmeanList = []
    years = []
    for i in range(len(inputFiles)):
        years.append(int(inputFiles[i].split('/')[1].split('_')[0]))
        datasets = gdal.Open(inputFiles[i])
        t_data = datasets.ReadAsArray().astype(np.float32)
        nan_index = np.isnan(t_data)
        t_data[nan_index] = np.nan
        t_data[np.where(t_data<=2)] = 1

        print(np.nansum(t_data)*64)

        # plt.imshow(t_data, vmax=1,vmin=0,cmap=diverging.RdYlGn_3.mpl_colormap)
        # # plt.imshow(t_data, cmap=diverging.RdYlGn_3.mpl_colormap)
        # # 添加色带
        # plt.colorbar()
        # # 用来正确显示中文
        # plt.rcParams['font.sans-serif'] = ['SimHei']
        # # 用来正确显示负号
        # plt.rcParams['axes.unicode_minus'] = False
        # # plt.savefig(outputpath + '/' + outname + '.png', dpi=600)
        # plt.show()
        # plt.clf()

        # fcmeanList.append(np.nanmean(t_data))

    # print(fcmeanList)
    # x = np.array(years)
    # y = np.array(fcmeanList)
    # z = np.polyfit(x, y, 1)
    # p = np.poly1d(z)
    # plt.plot(x, p(x)), 'r--'
    # equation = f'y = {round(z[0], 5)}x + {round(z[1], 4)}'
    # print(equation)
    # plt.annotate(equation, (3, 8), fontsize=12)
    #
    # x_axis_data = years  # x
    # y_axis_data = fcmeanList  # y
    #
    # plt.plot(x_axis_data, y_axis_data, 'o-', alpha=0.5, linewidth=1)  # 'bo-'表示蓝色实线，数据点实心原点标注
    # ## plot中参数的含义分别是横轴值，纵轴值，线的形状（'s'方块,'o'实心圆点，'*'五角星   ...，颜色，透明度,线的宽度和标签 ，
    #
    # plt.xlabel('年份')  # x_label
    # plt.ylabel('植被覆盖度平均值')  # y_label
    # # x轴标签旋转
    # plt.xticks(rotation=25)
    #
    # # 用来正确显示中文
    # plt.rcParams['font.sans-serif'] = ['SimHei']
    # # 用来正确显示负号
    # plt.rcParams['axes.unicode_minus'] = False
    # # 显示公式
    # plt.rcParams['text.usetex'] = True
    # # 添加标题
    # # plt.title('')
    # plt.show()


tifPath = r'E:\test\ndvi\fvc\2'  # 图像所在的文件夹
tifPaths = os.listdir(tifPath)  # 遍历整个文件夹下文件夹的名字  并返回一个列表
inputFiles = []
for path in tifPaths:
    path = tifPath+'/'+path
    inputFiles.append(path)
# 输出文件
outputpath = r'E:\test\ndvi\fvc'
# inputpath = r'D:\rh\modis\ori\14'

# ndvitif2fvcpng(inputFiles, outputpath)
fvc2fvcmeanlist(inputFiles)
