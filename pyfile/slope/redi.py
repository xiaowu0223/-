import os

from osgeo import gdal
from matplotlib import pyplot as plt
import numpy as np
from palettable.colorbrewer import diverging

def redi(zfile, slopefile, outputfile):
    # 打开文件
    datasets_z = gdal.Open(zfile)
    datasets_s = gdal.Open(slopefile)

    # 打开数据
    z_tif = datasets_z.ReadAsArray().astype(np.float32)
    s_tif = datasets_s.ReadAsArray().astype(np.float32)

    # # NAN——>-1
    # nan_index = np.isnan(tif)
    # tif[nan_index] = -2

    # slope
    s_tif[np.where(s_tif >= 0.0005)] = 30
    s_tif[np.where(s_tif <= -0.0005)] = 10
    s_tif[np.where(s_tif < 0.0005)] = 20

    s_tif[np.where(s_tif == 10)] = -1
    s_tif[np.where(s_tif == 20)] = 0
    s_tif[np.where(s_tif == 30)] = 1

    # z
    z_tif[np.where(z_tif >= 1.96)] = 30
    z_tif[np.where(z_tif <= -1.96)] = 10
    z_tif[np.where(z_tif < 1.96)] = 20

    z_tif[np.where(z_tif == 10)] = 2
    z_tif[np.where(z_tif == 20)] = 1
    z_tif[np.where(z_tif == 30)] = 2

    t_data = z_tif*s_tif


    # 设置色带
    # plt.imshow(t_data, vmin=0, vmax=1, cmap=diverging.Fall_7_r.mpl_colormap)
    plt.imshow(t_data, cmap=diverging.RdYlGn_3.mpl_colormap)
    # 添加色带
    plt.colorbar()
    # 用来正确显示中文
    plt.rcParams['font.sans-serif'] = ['SimHei']
    # 用来正确显示负号
    plt.rcParams['axes.unicode_minus'] = False
    # 添加标题
    plt.title('slope')
    plt.savefig('D:/rusult\sen+MK_30\mean_2/repython/result_py'+'.png', dpi=600)
    # plt.show()
    plt.clf()

    # 创建tif
    tif_driver = gdal.GetDriverByName('GTiff')
    out_ds = tif_driver.Create(outputfile, datasets_s.RasterXSize, datasets_s.RasterYSize, 1,
                               gdal.GDT_Float32)
    # 设置投影坐标
    out_ds.SetProjection(datasets_s.GetProjection())
    out_ds.SetGeoTransform(datasets_s.GetGeoTransform())
    # 写入数据
    out_band = out_ds.GetRasterBand(1)
    out_band.WriteArray(t_data)

def zslpoe(zfile, slopefile, outputfile):
    # 打开文件
    datasets_z = gdal.Open(zfile)
    datasets_s = gdal.Open(slopefile)

    # 打开数据
    z_tif = datasets_z.ReadAsArray().astype(np.float32)
    s_tif = datasets_s.ReadAsArray().astype(np.float32)

    t_data = z_tif*s_tif

    # 设置色带
    # plt.imshow(t_data, vmin=0, vmax=1, cmap=diverging.Fall_7_r.mpl_colormap)
    plt.imshow(t_data, cmap=diverging.RdYlGn_3.mpl_colormap)
    # 添加色带
    plt.colorbar()
    # 用来正确显示中文
    plt.rcParams['font.sans-serif'] = ['SimHei']
    # 用来正确显示负号
    plt.rcParams['axes.unicode_minus'] = False
    # 添加标题
    plt.title('slope')
    plt.savefig('D:/landsat/ndvi/max/fvc/max_ori_png/sen+MK_30.png', dpi=600)
    plt.show()
    plt.clf()

    # 创建tif
    tif_driver = gdal.GetDriverByName('GTiff')
    out_ds = tif_driver.Create(outputfile, datasets_s.RasterXSize, datasets_s.RasterYSize, 1,
                               gdal.GDT_Float32)
    # 设置投影坐标
    out_ds.SetProjection(datasets_s.GetProjection())
    out_ds.SetGeoTransform(datasets_s.GetGeoTransform())
    # 写入数据
    out_band = out_ds.GetRasterBand(1)
    out_band.WriteArray(t_data)


if __name__ == '__main__':
    # inputpath = r'D:\rh\rh_5036pre\tif\test\mod\1'
    # outputpath = r'D:\rh\rh_5036pre\tif\test\mod'
    # tifPaths = os.listdir(inputpath)  # 遍历整个文件夹下文件夹的名字  并返回一个列表
    # inputFiles = []
    # for path in tifPaths:
    #     print(path)
    #     re(inputpath+'/'+path,  outputpath+'/'+path)
    #

    # inputFile = 'D:/rusult/sen+MK_30/z.tif'
    # outputfile = 'D:/rusult/sen+MK_30/repython/z.tif'

    zFile = 'D:/rusult\sen+MK_30/mean_2/z.tif'
    sFile = 'D:/rusult\sen+MK_30/mean_2/slope.tif'
    outputfile = 'D:/rusult\sen+MK_30\mean_2/repython/result_py.tif'
    redi(zFile, sFile, outputfile)
