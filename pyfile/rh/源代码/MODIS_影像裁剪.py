# -*- coding: utf-8 -*-
import arcpy
from arcpy import env
from arcpy.sa import *
import os
# Set environment settings
env.workspace = r"D:\A-Science\DataProcess\S2A\1"  # 待裁剪tif影像存放路径
outputpath = r"D:\A-Science\DataProcess\S2A\1"  # 输出结果影像存放路径
# Set local variables
rasters = arcpy.ListRasters("*", "tif")
inMaskData = r"D:\A-Science\DataProcess\toushp\tou.shp"  # shp文件存放路径及名称
for raster in rasters:
    # 去掉后缀和文件名中的'.'
    i = 0
    file_name = raster.split('.')[i]
    i = i + 1
    print(file_name)
    # Check out the ArcGIS Spatial Analyst extension license
    arcpy.CheckOutExtension("Spatial")
    # Execute ExtractByMask
    outExtractByMask = ExtractByMask(raster, inMaskData)
    # Save the output
    outExtractByMask.save(outputpath + '/' + file_name + '_clip.tif')
print('finished!')

folder_path = r"D:\A-Science\DataProcess\S2A\1"
# 保留的文件扩展名
keep_extensions = [".tif", ".tiff"]
for file_name in os.listdir(folder_path):
    file_path = os.path.join(folder_path, file_name)
    if os.path.isfile(file_path) and not file_name.endswith(tuple(keep_extensions)):
        os.remove(file_path)
