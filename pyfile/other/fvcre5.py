import os

import numpy as np
from matplotlib import pyplot as plt
from osgeo import gdal
from palettable.colorbrewer import diverging

def fvc_re_5(inputFiles, outputpath):
    for i in range(len(inputFiles)):
        datasets = gdal.Open(inputFiles[i])
        fvc = datasets.ReadAsArray().astype(np.float32)
        fvc[np.where(fvc<=0)] = np.nan
        t_data = fvc

        print(inputFiles[i].split('/'))
        outname = inputFiles[i].split('/')[1].split('.')[0]
        # # 重分类
        # t_data[np.where(t_data < -1)] = 2
        # t_data[np.where(t_data <= 0)] = 3
        # t_data[np.where(t_data < 0.05)] = 4
        # t_data[np.where(t_data < 0.15)] = 5
        # t_data[np.where(t_data < 0.30)] = 6
        # t_data[np.where(t_data < 0.60)] = 7
        # t_data[np.where(t_data < 1)] = 8
        #
        # t_data = t_data-3

        t_data[np.where(t_data < 0.05)] = 1.5
        t_data[np.where(t_data < 0.15)] = 2.5
        t_data[np.where(t_data < 0.30)] = 4
        t_data[np.where(t_data < 0.60)] = 7
        t_data[np.where(t_data < 1)] = 10

        t_data = (t_data-1)/10


        # plt.imshow(fvc, cmap=diverging.RdYlGn_3.mpl_colormap)
        # # plt.imshow(t_data, cmap=diverging.RdYlGn_3.mpl_colormap)
        # # 添加色带
        # plt.colorbar()
        # # 用来正确显示中文
        # plt.rcParams['font.sans-serif'] = ['SimHei']
        # # 用来正确显示负号
        # plt.rcParams['axes.unicode_minus'] = False
        # # 添加标题
        # plt.title(outname)
        # # plt.savefig('D:\landsat/ndvi/rh_max/rh_landsat\max/fvc\png/2/fvcre5/'+outname + '_fvc5.png', dpi=600)
        # plt.show()
        # plt.clf()
        # # 创建tif
        nan_index = np.isnan(t_data)
        t_data[nan_index] = np.nan
        # fc[np.where(fc == 0)] = 0.0001
        tif_driver = gdal.GetDriverByName('GTiff')
        out_ds = tif_driver.Create(outputpath+'/'+outname+'.tif', datasets.RasterXSize, datasets.RasterYSize, 1,
                                   gdal.GDT_Float32)
        # 设置投影坐标
        out_ds.SetProjection(datasets.GetProjection())
        out_ds.SetGeoTransform(datasets.GetGeoTransform())
        # 写入数据
        out_band = out_ds.GetRasterBand(1)
        out_band.WriteArray(t_data)
if __name__ == '__main__':

    tifPath = r'E:\test\100mcut\point\fvc'  # 图像所在的文件夹
    tifPaths = os.listdir(tifPath)  # 遍历整个文件夹下文件夹的名字  并返回一个列表
    inputFiles = []
    for path in tifPaths:
        if path.endswith('.tif'):
            path = tifPath + '/' + path
            inputFiles.append(path)
    # 输出文件
    outputpath = r'E:\test\100mcut\point\fvc5'
    # inputpath = r'D:\rh\modis\ori\14'

    fvc_re_5(inputFiles, outputpath)
