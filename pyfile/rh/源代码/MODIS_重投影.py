import arcpy
import os
# 删除拼接后的其他栅格文件
def removeGivenFile(input_file):
    if os.path.exists(input_file):
        os.remove(input_file)
inDir=r'D:\A-Science\DataProcess\MODIS\1'
outDir=r'D:\A-Science\DataProcess\MODIS\1'
originReferenceFile=r'D:\A-Science\DataProcess\MODIS\20220813MODIS.tif'
referenceFile=r'D:\A-Science\DataProcess\shp\Export_Output.prj'
arcpy.CheckOutExtension("spatial")
arcpy.gp.overwriteOutput=1

arcpy.env.workspace=inDir
rasters=arcpy.ListRasters("*","tif")

for raster in rasters:
    print(raster)
    outName=outDir+'\\'+raster[:]+'_Reproject.tif'
    print(outName)
    arcpy.ProjectRaster_management(raster, outName,referenceFile, "#",'#','#','#',originReferenceFile)
    removeGivenFile(outName[0:-3] + "tfw")
    removeGivenFile(outName + ".aux.xml")
    removeGivenFile(outName + ".ovr")
    removeGivenFile(outName + ".xml")