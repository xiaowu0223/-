import os
import numpy as np
import rasterio
from matplotlib import pyplot as plt
from osgeo import gdal, gdalconst
from palettable.colorbrewer import diverging
from rasterio.merge import merge


def tif2png(inputFiles,output):
    nulllist = np.zeros((275, 409))
    temp = np.zeros((275, 409))
    j = 0
    for i in range(len(inputFiles)):
        temp_null = np.zeros((275, 409))
        datasets = gdal.Open(inputFiles[i])
        t_data = datasets.ReadAsArray().astype(np.float32)

        print(inputFiles[i].split('/'))
        outname = inputFiles[i].split('/')[1].split('.')[0]

        nan_index = np.isnan(t_data)
        t_data[nan_index] = 99
        temp_null[nan_index] = 1
        temp = temp+t_data
        nulllist = nulllist +temp_null
        j=j+1

    temp = temp - nulllist*99
    final = temp/j
    final[np.where(final == 0)] = np.nan


    plt.imshow(final, cmap=diverging.RdYlGn_3.mpl_colormap)
    # plt.imshow(t_data, cmap=diverging.RdYlGn_3.mpl_colormap)
    # 添加色带
    plt.colorbar()
    # 用来正确显示中文
    plt.rcParams['font.sans-serif'] = ['SimHei']
    # 用来正确显示负号
    plt.rcParams['axes.unicode_minus'] = False
    # 添加标题
    plt.title(outname)
    # plt.savefig(outputpath+'/'+outname + '.png', dpi=600)
    plt.show()
    plt.clf()

    # 创建tif
    tif_driver = gdal.GetDriverByName('GTiff')
    out_ds = tif_driver.Create(output, datasets.RasterXSize, datasets.RasterYSize, 1,
                               gdal.GDT_Float32)
    # 设置投影坐标
    out_ds.SetProjection(datasets.GetProjection())
    out_ds.SetGeoTransform(datasets.GetGeoTransform())
    # 写入数据
    out_band = out_ds.GetRasterBand(1)
    out_band.WriteArray(final)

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


tifPath = r'D:\modisdata\MOD11A2\re_8\2023'  # 图像所在的文件夹
tifPaths = os.listdir(tifPath)  # 遍历整个文件夹下文件夹的名字  并返回一个列表
inputFiles = []
for path in tifPaths:
    path = tifPath+'/'+path
    inputFiles.append(path)
# 输出文件
output = r'D:\modisdata\MOD11A2\average_2023.tif'
# inputpath = r'D:\rh\modis\ori\14'

# fvc2fvcmeanlist(inputFiles)
tif2png(inputFiles, output)

