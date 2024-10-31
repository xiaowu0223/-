import os
import arcpy

file_path = "MODIS/1/"
out_file_path = "MODIS/1/"
out_file_name = "20220813MODIS(1).tif"

file_name_list = os.listdir(file_path)

tif_file_path = file_path + file_name_list[0]
cell_size_x = arcpy.GetRasterProperties_management(tif_file_path, "CELLSIZEX")
cell_size = cell_size_x.getOutput(0)
value_type = arcpy.GetRasterProperties_management(tif_file_path, "VALUETYPE")
describe = arcpy.Describe(tif_file_path)
spatial_reference = describe.spatialReference

# 创建空的输出影像
arcpy.CreateRasterDataset_management(out_file_path, out_file_name, cell_size, "16_BIT_SIGNED", spatial_reference, "2")

# 拼接所有输入影像
input_files = [file_path + file for file in file_name_list]
out_file = out_file_path + out_file_name
arcpy.Mosaic_management(";".join(input_files), out_file)
folder_path = "MODIS/1/"

# 保留的文件扩展名
keep_extensions = [".tif", ".tiff"]


for file_name in os.listdir(folder_path):
    file_path = os.path.join(folder_path, file_name)
    if os.path.isfile(file_path) and not file_name.endswith(tuple(keep_extensions)):
        os.remove(file_path)