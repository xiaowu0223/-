from osgeo import gdal, ogr, osr

# 输入的 TIFF 文件和输出的 shapefile 文件名
input_tiff = r"D:\rh\1\lan20130804_ndvi_cut_cut.tif"
output_shp = r"D:\rh\shpfile/5036.shp"

# 打开 TIFF 文件
ds = gdal.Open(input_tiff)
if ds is None:
    print("无法打开 TIFF 文件")
    exit(1)

# 创建输出的 shapefile 数据源
driver = ogr.GetDriverByName("ESRI Shapefile")
output_ds = driver.CreateDataSource(output_shp)
if output_ds is None:
    print("创建 shapefile 数据源失败")
    exit(1)

# 获取 TIFF 文件的地理参考信息
transform = ds.GetGeoTransform()
srs = osr.SpatialReference(wkt=ds.GetProjection())

# 创建图层
output_layer = output_ds.CreateLayer("output", srs)

# 添加字段
field_defn = ogr.FieldDefn("value", ogr.OFTInteger)
output_layer.CreateField(field_defn)

# 从栅格转换为矢量
gdal.Polygonize(ds.GetRasterBand(1), None, output_layer, 0, [], callback=None)

# 关闭数据源
output_ds = None
