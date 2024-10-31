from osgeo import gdal
import numpy as np
from scipy.interpolate import interp2d

# 读取TIFF文件并转换为NumPy数组
dataset = gdal.Open(r'C:\应用\Science\远程\small1data\20200826MODIS_small.tif')
band = dataset.GetRasterBand(1)
img = band.ReadAsArray().astype(float)

# 定义原始图像和插值后图像的行列数
m, n = img.shape
p, q = m * 2, n * 2

# 定义原始图像和插值后图像的X坐标和Y坐标
x = np.arange(0, n)
y = np.arange(0, m)
xi = np.linspace(0, n-1, n)
yi = np.linspace(0, m-1, m)

# 进行双线性插值
f = interp2d(x, y, img, kind='linear')
img_interp = f(xi, yi)

# 将插值后的图像保存为TIFF文件
driver = gdal.GetDriverByName("GTiff")
output_file = r"C:\应用\Science\远程\small1data\20200826MODIS_smallcc.tif"
ds = driver.Create(output_file, img_interp.shape[1], img_interp.shape[0], 1, gdal.GDT_Float32)
ds.SetGeoTransform(dataset.GetGeoTransform())
ds.SetProjection(dataset.GetProjection())
ds.GetRasterBand(1).WriteArray(img_interp)
ds.FlushCache()
ds = None

print("插值后的图像已保存为TIFF文件：", output_file)