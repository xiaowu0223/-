import matplotlib.pyplot as plt
import numpy as np
import readandwritemodis as rw
from palettable.cartocolors import diverging
from palettable.colorbrewer import diverging
from osgeo import gdal
#
inputPath = r'F:\data\modis\A13nullwater'
outputPath = 'F:/data/modis/yearmax/a13'

tifListname, tifListpath = rw.getFileName2(inputPath, '.tif')
#
for i in range(int(len(tifListname)/3)):
# for i in range(1):
    outname = tifListname[i*3].split('-')[0]+'max.tif'
    print(i, outname)
    im_proj1, im_Geotrans1, im_data1 = rw.read_tif(tifListpath[i*3])
    im_proj2, im_Geotrans2, im_data2 = rw.read_tif(tifListpath[i*3+1])
    im_proj3, im_Geotrans3, im_data3 = rw.read_tif(tifListpath[i * 3 + 2])
    # print(im_Geotrans2, im_proj2)
    # ndarray数据类型转换np
    im_data1 = im_data1.astype(np.float32)
    im_data2 = im_data2.astype(np.float32)
    im_data3 = im_data2.astype(np.float32)
    # 取最大值
    im_data = np.maximum(im_data1, im_data2)
    im_data = np.maximum(im_data, im_data3)
    # print(im_data)
    # im_data[np.where(im_data==-0.3)]=np.nan

    # 保存ndvi最大值tif文件
    rw.write_tif(outputPath+'/'+outname, im_data, im_Geotrans1, im_proj1, gdal.GDT_Float32)
#
outputPath = 'F:/data/modis/yearmax/a13'
tifListname, tifListpath = rw.getFileName2(outputPath, '.tif')
fcmeanList = []
fcmeanList1 = []
fcList = []
print(len(tifListname))
fcmaxList = []
for i in range(len(tifListname)):
    print(i)
    nameList = tifListname[i]
    outname = nameList
    im_proj, im_Geotrans, im_data = rw.read_tif(tifListpath[i])
    # 修改为NAN值
    t_data = im_data.astype(np.float32)
    t_data[np.where(t_data == -0.3)] = np.nan
    t_data[np.where(t_data == 0)] = np.nan
    # print(t_data)

    # 获取最接近5%和95%对应的NDVI值
    ndvimin, ndvimax = np.nanpercentile(t_data, [5, 95], method='nearest')
    print(ndvimin, ndvimax)
    t_data[np.where(t_data < ndvimin)] = 0
    t_data[np.where(t_data > ndvimax)] = 1
    # 计算植被覆盖度
    fc = (t_data - ndvimin) / (ndvimax - ndvimin)
    fc[np.where(fc > 1)] = 1
    fcList.append(fc)
    # fc[np.where(fc <= 0)] = np.nan
    fcmeanList.append(np.nanmean(fc))
    # fcmeanList1.append(np.nanmean(fc))
print(fcmeanList)

    # # 设置色带
    # # plt.imshow(fc, vmin=0, vmax=1, cmap=diverging.Fall_7_r.mpl_colormap)
    # plt.imshow(fc, vmin=0, vmax=1, cmap=diverging.RdYlGn_3.mpl_colormap)
    # # 添加色带
    # plt.colorbar()
    # # 用来正确显示中文
    # plt.rcParams['font.sans-serif'] = ['SimHei']
    # # 用来正确显示负号
    # plt.rcParams['axes.unicode_minus'] = False
    # # 添加标题
    # plt.title(outname+'植被覆盖度(250m)')
    # plt.savefig('F:/data/pyfvc/'+outname, dpi=300)
    # # plt.show()
    # plt.clf()
    #
    # # 分级显示
    # # fcmin, fcmax = np.nanpercentile(fc, [5, 95], method='nearest')
    # fc[np.where(fc < 0.05)] = 0.05
    # fc[np.where(0.05 <= fc.all() < 0.15)] = 0.10
    # fc[np.where(0.15 <= fc.all() < 0.3)] = 0.20
    # fc[np.where(0.3 <= fc.all() < 0.6)] = 0.45
    # fc[np.where(0.6 <= fc.all() < 1.0)] = 0.75
    # # 设置色带
    # plt.imshow(fc, cmap=diverging.RdYlGn_3.mpl_colormap)
    # # 添加色带
    # plt.colorbar()
    # # 用来正确显示中文
    # plt.rcParams['font.sans-serif'] = ['SimHei']
    # # 用来正确显示负号
    # plt.rcParams['axes.unicode_minus'] = False
    # # 添加标题
    # plt.title('植被覆盖度等级')
    # plt.savefig(r'F:/data/pyfvc/q1fvcto5/'+outname, dpi=300)
    # # plt.show()
#     plt.clf()
#
# fcmean1 =[]
# fcmean2 =[]
# fcmean3 =[]
# for i in range(int(len(fcmeanList)/3)):
#     # mean = round((fcmeanList[i*3] + fcmeanList[i*3+1]+fcmeanList[i*3+2])/3, 4)
#     fcmean1.append(fcmeanList[i])
#     fcmean2.append(fcmeanList[i * 3+1])
#     fcmean3.append(fcmeanList[i*3+2])
#     # fc[np.where(fc < -0.1)] = np.nan
# print(fcmean1)
# print(fcmean2)
# print(fcmean3)

#
# year = [2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023]
# x_axis = year  # x
# y_axis = fcmean1  # y
# for x, y in zip(x_axis, y_axis):
#     plt.text(x, y + 0.3, '%.00f' % y, ha='center', va='bottom', fontsize=7.5)  # y_axis_data1加标签数据
# plt.plot(x_axis, y_axis, 'bo-', alpha=0.5, linewidth=1, label='7-fvc')  # 'bo-'表示蓝色实线，数据点实心原点标注
## plot中参数的含义分别是横轴值，纵轴值，线的形状（'s'方块,'o'实心圆点，'*'五角星   ...，颜色，透明度,线的宽度和标签 ，
#
# year = [2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023]
# x_axis = year  # x
# y_axis = fcmean2  # y
# for x, y in zip(x_axis, y_axis):
#     plt.text(x, y + 0.3, '%.00f' % y, ha='center', va='bottom', fontsize=7.5)  # y_axis_data1加标签数据
# plt.plot(x_axis, y_axis, 'go-', alpha=0.5, linewidth=1, label='8-fvc')  # 'bo-'表示蓝色实线，数据点实心原点标注
# ## plot中参数的含义分别是横轴值，纵轴值，线的形状（'s'方块,'o'实心圆点，'*'五角星   ...，颜色，透明度,线的宽度和标签 ，
#
# year = [2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023]
# x_axis = year  # x
# y_axis = fcmean3  # y
# for x, y in zip(x_axis, y_axis):
#     plt.text(x, y + 0.3, '%.00f' % y, ha='center', va='bottom', fontsize=7.5)  # y_axis_data1加标签数据
# plt.plot(x_axis, y_axis, 'yo-', alpha=0.5, linewidth=1, label='8-fvc')  # 'bo-'表示蓝色实线，数据点实心原点标注
# ## plot中参数的含义分别是横轴值，纵轴值，线的形状（'s'方块,'o'实心圆点，'*'五角星   ...，颜色，透明度,线的宽度和标签 ，
#

# # 设置色带
# plt.imshow(fcmean, cmap=plt.colormaps.get_cmap('RdYlGn'))
# # 添加色带
# plt.colorbar()
# # 用来正确显示中文
# plt.rcParams['font.sans-serif'] = ['SimHei']
# # 用来正确显示负号
# plt.rcParams['axes.unicode_minus'] = False
# # # 添加标题
# # plt.title(outname+'植被覆盖度')
# # plt.savefig('F:/data/pyfvc/'+outname, dpi=300)
# plt.show()
# plt.clf()

