# -*- coding: utf-8 -*-
import os
import arcpy
hdf_file_path="MODIS/1/"
tif_file_path="MODIS/1/"
hdf_file_name_list=os.listdir(hdf_file_path)
for hdf_file in hdf_file_name_list:
    if os.path.isdir(hdf_file_path+hdf_file):
        file_name_temp=hdf_file
        hdf_file_name_list_new=os.listdir(hdf_file_path+hdf_file)
        for hdf_file in hdf_file_name_list_new:
            tif_file_name=hdf_file[:]+".tif"
            data=arcpy.ExtractSubDataset_management(hdf_file_path+file_name_temp+'/'+hdf_file,tif_file_path+tif_file_name,"0;6")
    else:
            tif_file_name=hdf_file[:]+".tif"
            data=arcpy.ExtractSubDataset_management(hdf_file_path+hdf_file,tif_file_path+tif_file_name,"0;6")
for file in os.listdir(tif_file_path):
    if file.endswith(".hdf.tfw") or file.endswith("xml") or file.endswith("ovr"):
        os.remove(os.path.join(tif_file_path, file))