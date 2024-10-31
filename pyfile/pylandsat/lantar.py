from osgeo import gdal
import rasterio
from rasterio import plot
import matplotlib.pyplot as plt
import numpy as np
import os
from rasterio import transform

filepath = r"D:/landsat/45tiff/7/60/"

pathlist = os.listdir(filepath)  # 遍历整个文件夹下文件夹的名字  并返回一个列表
print(pathlist)
for i in pathlist:
    product_path = filepath+'/'+i
    print(product_path)
    band4path = product_path
    band4 = rasterio.open(band4path)
    red = band4.read(1).astype('float64')
    nir = band4.read(2).astype('float64')

    # 植被生理参数ndvi
    ndvi = (nir - red) / (nir + red)

    ndvi_output_path = r"D:\landsat\ndvi\7\60"
    output_ndvi = ndvi_output_path + '/' + str(i.split('.')[0]) + '_ndvi' + '.tif'
    ndviImage = rasterio.open(output_ndvi, 'w', driver='Gtiff', width=band4.width, height=band4.height,
                              count=1, crs=band4.crs, transform=band4.transform, dtype='float64')
    ndviImage.write(ndvi, 1)
    ndviImage.close()
