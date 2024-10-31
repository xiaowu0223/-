import arcpy
from arcpy.sa import *

# 设置工作空间和输出路径
arcpy.env.workspace = r"D:\A-Science\DataProcess\MODIS"
out_folder_path = r"D:\A-Science\DataProcess\MODIS"

# 获取输入数据集列表
input_rasters = arcpy.ListRasters("*", "TIF")

# 循环遍历所有输入数据集
for input_raster in input_rasters:
    # 构建输出数据集名称
    output_raster = out_folder_path + "\\" + input_raster[:-4] + "_resampled.tif"

    # 进行重采样
    arcpy.Resample_management(input_raster, output_raster, "34.299894946338114 34.299894946338114", "BILINEAR")