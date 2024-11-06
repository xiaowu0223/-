import glob
import os
from osgeo import gdal
import tarfile
import rasterio
from matplotlib import pyplot as plt
import numpy as np
import re

def un_tar(filename,target_dir):
    """
    解压tar文件
    :param filename: 需要解压的tar文件
    :param target_dir: 解压目标路径
    :return:
    """
    with tarfile.open(filename, 'r:') as tar: #打开tar文件
        tar.extractall(target_dir)  #解压文件到指定目录
        tar.close()

def image_read(base_raster):
    """
    读取图像信息
    :param base_raster: 指定波段图像
    :return: 返回图像信息
    """
    dataset01 = gdal.Open(base_raster)
    width, height, bands = dataset01.RasterXSize, dataset01.RasterYSize, dataset01.RasterCount  # 获取影像行列和波段数
    proj = dataset01.GetProjection()  # 获取影像投影信息
    geotrans = dataset01.GetGeoTransform()  # 获取仿射矩阵, 六参数
    img_data = dataset01.GetRasterBand(1).ReadAsArray().astype(np.float32)
    # print(img_data)
    return width, height, bands, proj, geotrans, img_data

def image_write(output_file, proj, geotrans, new_data):
    """
    :param output_file: 输出路径
    :param proj: 投影信息
    :param geotrans: 仿射矩阵
    :param new_data: 导入的新数据
    :return:
    """
    # width, height, bands, datatype = image_read()
    # X = new_data
    # width = np.size(X, 0)  # 计算 X 的行数
    # height = np.size(X, 1)  # 计算 X 的列数
    # bands = len(new_data)
    #判断栅格数据的数据类型
    if 'int8' in new_data.dtype.name:
        datatype = gdal.GDT_Byte
    elif 'int16' in new_data.dtype.name:
        datatype = gdal.GDT_UInt16
    else:
        datatype = gdal.GDT_Float32
    # 获取栅格数据的波段数量, 行数和列数
    if len(new_data.shape) == 3:
        bands, height, width = new_data.shape
    else:
        bands = 1
        height, width = new_data.shape

    driver = gdal.GetDriverByName('GTIFF') #数据类型（必须给定）
    dataset = driver.Create(output_file, width, height, bands, datatype)
    dataset.SetGeoTransform(geotrans) #写入仿射矩阵
    dataset.SetProjection(proj)  #写入投影
    #逐波段写入数据
    if len(new_data) == 1:
        dataset.GetRasterBand(1).WriteArray(new_data)
    else:
        for im_band in range(len(new_data)):
            dataset.GetRasterBand(im_band+1).WriteArray(new_data[im_band])


def layerstack(inputfile,output_file):
    """
    将Landsat所有波段合成为一个多光谱影像并保存成tif文件
    :param inputfile: 输入的Landsat影像的文件夹
    :param outputfile:输出的多光谱tif文件夹
    :return:
    """
    filename = os.path.basename(inputfile)
    satellite_ID = filename.split('_')[0] #获取卫星传感器信息，是L4/5还是L8/9
    band_files = []

    #判断卫星传感器类型，确定读取的波段数量
    if satellite_ID == 'LT04' or satellite_ID == 'LT05':
        band_files = glob.glob(os.path.join(inputfile + '\\' + "*B[1-5].TIF"))
    elif satellite_ID == 'LC08' or satellite_ID == 'LC09':
        band_files = glob.glob(os.path.join(inputfile + '\\' + "*B[1-7].TIF"))

    #选择第一个波段，获取行列，投影和仿射参数
    base_raster = band_files[0]
    width, height, bands, proj, geotrans, img_data = image_read(base_raster)

    #构建一个空数组用来存放所有波段数据
    new_data = np.zeros(shape=(2, height, width))

    # 获取所有波段信息
    # for i in range(len(band_files)):
    #     data_array=image_read(band_files[i])[5]
    #     new_data[i,:,:]=data_array

    # 获取4(red)/5(nir)波段数据
    data_array = image_read(band_files[3])[5]
    new_data[0, :, :] = data_array
    data_array = image_read(band_files[4])[5]
    new_data[1, :, :] = data_array

    # 植被生理参数ndvi
    red = new_data[0, :, :].astype('float64')
    nir = new_data[1, :, :].astype('float64')
    ndvi = (nir - red) / (nir + red)
    # 排除异常值,使用np.clip函数来限制ndvi的值在-1到1之间
    ndvi = np.clip(ndvi, -1, 1)
    # NAN——>0
    nan_index = np.isnan(ndvi)
    ndvi[nan_index] = 0

    ndvi_da=np.zeros(shape=(2, height, width))
    ndvi_da[0,:,:]=ndvi

    #将多光谱数据写入影像
    image_write(output_file, proj, geotrans, ndvi_da)

if __name__ == '__main__':
    # 使用到的文件夹
    input_dir = r'F:\landsat\lan_01_tar' # 压缩文件文件夹
    output_dir = r'F:\landsat\lan_02_ori' # 解压文件存储
    lan_dir = output_dir # landsat文件，同上解压文件路径一致
    filepath = r"F:\landsat\lan_03_ndvi" # 45波段tiff文件存储位置

    # 解压指定文件夹下的Landsat文件
    dirs = os.listdir(input_dir)
    for dir in dirs:
        if not os.path.exists(input_dir+'/'+dir[:-4]):
            print('outdir:'+input_dir+'/'+dir[:-4])
            os.mkdir(input_dir+'/'+dir[:-4])

        un_tar(input_dir+'/'+dir, output_dir+'/'+dir[:-4])

    # 提取Landsat文件夹中的4/5波段(red/nir)计算ndvi后转存为tiff文件
    dirs = os.listdir(lan_dir)
    for dir in dirs:
        input_dir = lan_dir+'/'+dir
        # print(input_dir.split('_'))
        if not os.path.exists(input_dir):
             os.mkdir(input_dir)

        date = input_dir.split('_')[4]+'_'+input_dir.split('_')[5]
        output_file = filepath+'/'+date+'.tif'
        print('outputfile:'+output_file)
        layerstack(input_dir, output_file)

