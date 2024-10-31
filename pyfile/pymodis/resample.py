import os

from osgeo import gdal, gdalconst


def resample(srcfile, inputfile, outputfile):
    # 打开原始数据和目标数据
    src_ds = gdal.Open(srcfile)
    dst_ds = gdal.Open(inputfile)

    # 获取原始数据和目标数据的地理信息
    src_geo = src_ds.GetGeoTransform()
    print(src_geo)
    dst_geo = dst_ds.GetGeoTransform()
    print(dst_geo)

    # # 判断原始数据和目标数据的地理信息是否一致
    # if src_geo != dst_geo:
    #     # 修改原始数据的地理信息为目标数据的地理信息
    #     src_ds.SetGeoTransform(dst_geo)

    # 使用 gdal 的重采样方法进行重采样
    resampled_ds = gdal.Warp(outputfile, src_ds, xRes=30, yRes=-30,
                             resampleAlg=gdalconst.GRA_NearestNeighbour,)

    # # 关闭数据集
    # src_ds = None
    # dst_ds = None
    # resampled_ds = None

def check_alignment(raster1, raster2):
    # 打开两个栅格数据集
    ds1 = gdal.Open(raster1)
    ds2 = gdal.Open(raster2)

    # 获取两个数据集的地理变换参数
    gt1 = ds1.GetGeoTransform()
    gt2 = ds2.GetGeoTransform()

    # 检查地理变换参数是否一致
    if gt1 == gt2:
        print("像元对齐")
    else:
        print("像元不对齐")

    # 关闭数据集
    ds1 = None
    ds2 = None

# 例：检查两个栅格数据集是否像素对齐
if __name__ == '__main__':
    inputpath = r'D:\rh\modis\ori\14'
    outputpath = r'D:\rh\modis\re_30m'
    dstfile = r'D:\rh\landsat\3036\cut\133036_20220706_ndvi_cut_cut.tif'
    tifPaths = os.listdir(inputpath)  # 遍历整个文件夹下文件夹的名字  并返回一个列表
    inputFiles = []
    for path in tifPaths:
        print(path)
        resample(inputpath+'/'+path, dstfile, outputpath+'/'+path)
        check_alignment(dstfile, outputpath + '/' + path)


