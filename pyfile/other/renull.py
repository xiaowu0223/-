import os

from osgeo import gdal
from matplotlib import pyplot as plt
import numpy as np
from palettable.colorbrewer import diverging

def rewrong(inputfile1, inputfile2, outputfile):
    # 打开文件
    datasets1 = gdal.Open(inputfile1)
    datasets2 = gdal.Open(inputfile2)

    # 打开数据（第一个波段
    tif1 = datasets1.ReadAsArray().astype(np.float32)
    print(tif1.shape)
    tif2 = datasets2.ReadAsArray().astype(np.float32)
    print(tif2.shape)

    # NAN——>-1

    tif1[np.where(tif1 == -1)] = np.nan
    nan_index = np.isnan(tif2)
    tif2[nan_index] = -1

    # # 去除多余值
    nan_index = np.isnan(tif1)
    tif2[nan_index] = -1
    # tif2[np.where(tif2 <= -2)] = -1

    tif2[np.where(tif2 < -1)] = -1
    tif2[np.where(tif2 > 1)] = 1
    # tif2[np.where(tif2 == 0)] = -1

    # 设置色带
    # plt.imshow(t_data, vmin=0, vmax=1, cmap=diverging.Fall_7_r.mpl_colormap)
    plt.imshow(tif2, cmap=diverging.RdYlGn_3.mpl_colormap)
    # 添加色带
    plt.colorbar()
    # 用来正确显示中文
    plt.rcParams['font.sans-serif'] = ['SimHei']
    # 用来正确显示负号
    plt.rcParams['axes.unicode_minus'] = False
    # 添加标题
    plt.title('2020年8月植被覆盖度(30m)')
    # plt.savefig('D:/landsat/ndvi/max/fvc/max_ori_png/2008_ndvimax_fvc.png', dpi=600)
    plt.show()
    plt.clf()

    # 创建tif
    tif_driver = gdal.GetDriverByName('GTiff')
    out_ds = tif_driver.Create(outputfile, datasets2.RasterXSize, datasets2.RasterYSize, 1,
                               gdal.GDT_Float32)
    # 设置投影坐标
    out_ds.SetProjection(datasets2.GetProjection())
    out_ds.SetGeoTransform(datasets2.GetGeoTransform())
    # 写入数据
    out_band = out_ds.GetRasterBand(1)
    out_band.WriteArray(tif2)

    # t_data[np.where(t_data <= -0.3)] = np.nan
    # t_data[np.where(t_data == 0)] = np.nan

if __name__ == '__main__':
    srcfile = r'D:\rh\rh_4036pre\tif\pre\lan210702_cut.tif'  # 修改参考
    inputpath = r'D:\rh\modis\re_30m\cut\7\4036\1'
    outputpath = r'D:\rh\modis\re_30m\cut\7\4036'
    tifPaths = os.listdir(inputpath)  # 遍历整个文件夹下文件夹的名字  并返回一个列表
    inputFiles = []
    for path in tifPaths:
        print(path)
        rewrong(srcfile, inputpath+'/'+path,  outputpath+'/'+path)
