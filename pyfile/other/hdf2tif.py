from matplotlib import pyplot as plt
from osgeo import gdal, osr
from osgeo import gdal_array
import os
import time
import numpy as np
from palettable.colorbrewer import diverging


# 脚本目的:批量读取tif文件并进行几何校正,定标和投影转换,裁剪
# 第一个函数:批量读取文件夹中hdf格式的modis产品数据并进行几何校正(WGS84)

def readHdfWithGeo(hdfFloder, saveFloder):
    # 获取输入文件夹中所有的文件名
    hdfNameList = os.listdir(hdfFloder)
    # 遍历文件名列表中所有文件
    for i in range(len(hdfNameList)):
        # 获取文件名后缀
        dirname, basename = os.path.split(hdfNameList[i])
        filename, txt = os.path.splitext(basename)
        # 判断文件后缀是否为 .hdf
        if txt == '.hdf':
            hdfPath = hdfFloder + os.sep + hdfNameList[i]
            # 打开hdf文件
            datasets = gdal.Open(hdfPath)
            # 打开子数据集
            dsSubDatasets = datasets.GetSubDatasets()
            # print(datasets)
            #  获取子数据集的个数
            # SubDatasetsNum = len(datasets.GetSubDatasets())
            #  输出各子数据集的信息
            # print("子数据集一共有{0}个: ".format(SubDatasetsNum))

            # # 打开ndvi数据（第一个波段
            ndviRaster = gdal.Open(dsSubDatasets[12][0])
            # 获取元数据
            metaData = datasets.GetMetadata()
            # for key, value in metaData.items():
            #   print('{key}:{value}'.format(key = key, value = value))
            # 获取数据时间
            time = metaData['RANGEBEGINNINGDATE']
            # 命名输出完整路径文件名
            outName = saveFloder + os.sep + time + '.tif'

            # 进行几何校正
            geoData = gdal.Warp(outName, ndviRaster,
                                dstSRS='EPSG:4326', format='GTiff',
                                resampleAlg=gdal.GRA_Bilinear)
            del geoData
            print('{outname} read deal end'.format(outname=outName))

'''
第二个函数:批量读取tif文件(适用于多波段tif文件)存入数组,并进行定标
'''
def readTifAsArray(tifPath):
    dataset = gdal.Open(tifPath)
    if dataset == None:
        print(tifPath + "文件错误")
        return tifPath

    image_datatype = dataset.GetRasterBand(1).DataType
    row = dataset.RasterYSize
    col = dataset.RasterXSize
    nb = dataset.RasterCount
    proj = dataset.GetProjection()
    gt = dataset.GetGeoTransform()

    if nb != 1:
        array = np.zeros((row, col, nb),
                         dtype=gdal_array.GDALTypeCodeToNumericTypeCode(
                             image_datatype))
        for b in range(nb):
            band = dataset.GetRasterBand(b + 1)
            nan = band.GetNoDataValue()
            array[:, :, b] = band.ReadAsArray()
    else:
        array = np.zeros((row, col),
                         dtype=gdal_array.GDALTypeCodeToNumericTypeCode(
                             image_datatype))
        band = dataset.GetRasterBand(1)
        nan = band.GetNoDataValue()
        array = band.ReadAsArray()
    return array, nan, gt, proj

'''  
第三个函数:写出tif文件
'''
def writeTiff(im_data, nan, im_geotrans, im_proj, path):
    if 'int8' in im_data.dtype.name:
        datatype = gdal.GDT_Byte
    elif 'int16' in im_data.dtype.name:
        datatype = gdal.GDT_UInt16
    else:
        datatype = gdal.GDT_Float32
    if len(im_data.shape) == 3:
        im_bands, im_height, im_width = im_data.shape
    elif len(im_data.shape) == 2:
        im_data = np.array([im_data])
        im_bands, im_height, im_width = im_data.shape

    driver = gdal.GetDriverByName("GTiff")
    dataset = driver.Create(path, int(im_width), int(im_height), int(im_bands), datatype)

    if (dataset != None):
        dataset.SetGeoTransform(im_geotrans)  # 写入仿射变换参数
        dataset.SetProjection(im_proj)  # 写入投影
    for i in range(im_bands):
        dataset.GetRasterBand(i + 1).WriteArray(im_data[i])
        outBand = dataset.GetRasterBand(i + 1)
        outBand.FlushCache()
        outBand.SetNoDataValue(nan)
    del dataset

'''
第四个函数:批量进行定标计算
'''

def cal(tifFloder, saveFloder, scale):
    tifNameList = os.listdir(tifFloder)

    for i in range(len(tifNameList)):

        filename, txt = os.path.splitext(tifNameList[i])

        if txt == '.tif':
            tifPath = tifFloder + os.sep + tifNameList[i]
            array = readTifAsArray(tifPath)
            outName = saveFloder + os.sep + filename + '_cal' + txt
            calData = writeTiff(array[0] / scale, array[1] / scale,
                                array[2], array[3], outName)
            print('{filename} cal deal end '.format(filename=outName))
            del calData

'''
第五个函数:批量进行重投影
'''
def reproject(tifFloder, saveFloder, proj4):
    tifNameList = os.listdir(tifFloder)

    srs = osr.SpatialReference()
    srs.ImportFromProj4(proj4)

    for i in range(len(tifNameList)):

        filename, txt = os.path.splitext(tifNameList[i])

        if txt == '.tif':
            tifPath = tifFloder + os.sep + tifNameList[i]
            outName = saveFloder + os.sep + filename + '_rep' + txt
            # reproData = gdal.Warp(outName, tifPath, dstSRS=srs,
            reproData = gdal.Warp(outName, tifPath, dstSRS='EPSG:4326',
          #                         xRes=1000, yRes=1000,  #压缩大小
                                  resampleAlg=gdal.GRA_Bilinear,
                                  outputType=gdal.GDT_Float32)
            print('{filename} deal end '.format(filename=outName))
            del reproData

'''
第六个函数:批量进行裁剪
'''

def cut(tifFloder, saveFloder, shpFile):
    tifNameList = os.listdir(tifFloder)

    for i in range(len(tifNameList)):

        filename, txt = os.path.splitext(tifNameList[i])

        if txt == '.tif':
            tifPath = tifFloder + os.sep + tifNameList[i]
            outName = saveFloder + os.sep + filename +'_cut'+ txt
            cut_ds = gdal.Warp(outName, tifPath,
                               cutlineDSName=shpFile,
                               cropToCutline=True,
                               srcNodata=0,
                               dstNodata=np.nan)
            print('{filename} deal end '.format(filename=outName))
            del cut_ds


# ndvi计算
def ndvi(reddir, nirdir, outputpath):
    redList = os.listdir(reddir)
    nirList = os.listdir(nirdir)

    for i in range(len(redList)):
        filename = redList[i].split('_')[0]
        redPath = reddir + '/' + redList[i]
        nirPath = nirdir + '/' + nirList[i]
        dataset1 = gdal.Open(redPath)
        dataset2 = gdal.Open(nirPath)

        # 红波段
        R = dataset1.ReadAsArray().astype(np.float32)
        R[np.where(R > 16000)] = np.nan
        R[np.where(R < -100)] = np.nan
        # R[np.where(R == 2)] = np.nan

        # 近红外波段
        NIR = dataset2.ReadAsArray().astype(np.float32)
        NIR[np.where(NIR > 16000)] = np.nan
        NIR[np.where(NIR < -100)] = np.nan
        # NIR[np.where(R == 2)] = np.nan

        # 计算ndvi
        ndvi = (NIR - R) / (NIR + R)
        ndvi[np.where(ndvi > 1)] = 2
        ndvi[np.where(ndvi < -1)] = -2

        # NAN——>0
        # nan_index = np.isnan(ndvi)
        # ndvi[nan_index] = 0
        # 创建tif
        outname = ''
        plt.imshow(ndvi, vmin=-1, vmax=1, cmap=diverging.RdYlGn_3.mpl_colormap)
        # 添加色带
        plt.colorbar()
        # 用来正确显示中文
        plt.rcParams['font.sans-serif'] = ['SimHei']
        # 用来正确显示负号
        plt.rcParams['axes.unicode_minus'] = False
        # 添加标题
        plt.title('植被覆盖度(30m)')
        # plt.savefig('F:/data/高分/maduo/gaofen_maduo.png', dpi=350)
        plt.show()
        plt.clf
        tif_driver = gdal.GetDriverByName('GTiff')
        out_ds = tif_driver.Create(outputpath+'/'+filename.split('.')[0] + '_ndvi.tif', dataset1.RasterXSize, dataset1.RasterYSize, 1, gdal.GDT_Float32)
        # 设置投影坐标
        out_ds.SetProjection(dataset1.GetProjection())
        out_ds.SetGeoTransform(dataset1.GetGeoTransform())
        # 写入数据
        out_band = out_ds.GetRasterBand(1)
        out_band.WriteArray(ndvi)

#
# start = time.time()
#
# readHdfWithGeo(r'D:\modisdata\MOD09GA\7\orihdf\h25v05',
#                r'D:\modisdata\MOD09GA\7\re_1\h25v05\nir')
# end = time.time()
# print('deal spend: {s} s'.format(s=end - start))
#
# start = time.time()
# cal(r'D:\modisdata\MOD09GA\7\re_1\h25v05\nir',
#     r'D:\modisdata\MOD09GA\7\re_2\h25v05\nir', 10000)
# end = time.time()
# print('cal deal spend: {s} s'.format(s=end - start))
#
# start = time.time()
# reproject(r'D:\modisdata\MOD09GA\7\re_2\h25v05\nir',
#           r'D:\modisdata\MOD09GA\7\re_3\h25v05\nir',
#           '+proj=aea +lat_0=0 +lon_0=105 +lat_1=25 +lat_2=47 +x_0=0 +y_0=0 +datum=WGS84 +units=m +no_defs')
# end = time.time()
# print('reprojection deal spend: {s} s'.format(s=end - start))
# # 裁剪
# start = time.time()
# cut(r'E:\chaz\1',
#     r'E:\chaz',
#     r'F:\data\shpfile\Export_Output.shp')
#     # r'F:\data\shpfile\waternull.shp')
#     # r'D:\rh\shpfile\maduo_jv.shp')
# #     r'D:\rh\shpfile\5036_2.shp')
# #         r'D:\三江源区范围数据集（2018）\The Boundary_Drainage_Basin of Sanjiangyuan\Sanjiangyuan_Boundary.shp')
# end = time.time()
# print('deal spend: {s} s'.format(s=end - start))

# start = time.time()
# 拼接
# def match(outputfilePath, inputfilePath1, inputfilePath2):
#     inputfileList1 = os.listdir(inputfilePath1)
#     inputfileList2 = os.listdir(inputfilePath2)
#     for i in range(len(inputfileList1)):
#         gdal.Warp(outputfilePath + '/' + inputfileList1[i],
#                   [inputfilePath1 + '/' + inputfileList1[i], inputfilePath2 + '/' + inputfileList2[i]], options=[])
# outputfilePath = r'D:\modisdata\MOD09GQ\re_5\red'
# inputfilePath1 = r'D:\modisdata\MOD09GQ\re_4\h25v05\red'
# inputfilePath2 = r'D:\modisdata\MOD09GQ\re_4\h26v05\red'
# match(outputfilePath, inputfilePath1, inputfilePath2)
# end = time.time()
# print('deal spend: {s} s'.format(s=end - start))
# #
# ndvi计算
start = time.time()
ndvi(r'F:\modisdata\MOD09GQ\re_5\red',
     r'F:\modisdata\MOD09GQ\re_5\nir',
     r'F:\modisdata\MOD09GQ\re_5\ndvi')
end = time.time()

# 最大值合成
def maxndvi(filedir1, filedir2, outputpath):
    fileList1 = os.listdir(filedir1)
    fileList2 = os.listdir(filedir2)

    for i in range(len(fileList1)):
        filename = fileList1[i].split('_')[0]
        print(filename)
        filePath1 = filedir1 + '/' + fileList1[i]
        filePath2 = filedir2 + '/' + fileList2[i]
        dataset1 = gdal.Open(filePath1)
        dataset2 = gdal.Open(filePath2)

        # 去除无效值
        file1 = dataset1.ReadAsArray().astype(np.float32)
        file1[np.where(file1 > 2)] = np.nan
        file1[np.where(file1 < -2)] = np.nan
        # file1[np.where(file1 == 0)] = -1
        # R[np.where(R == 2)] = np.nan
        file2 = dataset2.ReadAsArray().astype(np.float32)
        # file2[np.where(file2 > 2)] = np.nan
        # file2[np.where(file2 < -2)] = np.nan
        # file2[np.where(file2 == 0)] = -1
        plt.imshow(file2, cmap=diverging.RdYlGn_3.mpl_colormap)
        # 添加色带
        plt.colorbar()
        # 用来正确显示中文
        plt.rcParams['font.sans-serif'] = ['SimHei']
        # 用来正确显示负号
        plt.rcParams['axes.unicode_minus'] = False
        # 添加标题
        plt.title('植被覆盖度(30m)')
        # plt.savefig('F:/data/高分/maduo/gaofen_maduo.png', dpi=350)
        plt.show()
        plt.clf

        # 最大值合成
        max_data = np.maximum(file1, file2)
        # NIR[np.where(R == 2)] = np.nan

        # NAN——>0
        # nan_index = np.isnan(ndvi)
        # ndvi[nan_index] = 0
        # 创建tif
        outname = ''
        tif_driver = gdal.GetDriverByName('GTiff')
        out_ds = tif_driver.Create(outputpath+'/'+filename + '.tif', dataset1.RasterXSize, dataset1.RasterYSize, 1, gdal.GDT_Float32)
        # 设置投影坐标
        out_ds.SetProjection(dataset1.GetProjection())
        out_ds.SetGeoTransform(dataset1.GetGeoTransform())
        # 写入数据
        out_band = out_ds.GetRasterBand(1)
        out_band.WriteArray(max_data)

# start = time.time()
# maxndvi(r'D:\modisdata\MOD09GA\temper\test1',
#      r'D:\modisdata\MOD09GA\temper\test2',
#      r'D:\modisdata\MOD09GA\temper\re_6')
# end = time.time()
