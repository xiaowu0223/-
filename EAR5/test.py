# -*- coding: utf-8 -*-
import matplotlib
from netCDF4 import Dataset
import numpy as np
import sys
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.basemap import Basemap
from pandas import DataFrame
#数据读入
nc=Dataset(r'D:\process\pycharm\project\test01\files\test01.nc')

print(nc.variables.keys())

#取出各variable的数据看看,数据格式为numpy数组
for var in nc.variables.keys():
    data=nc.variables[var][:].data
    print(var,data.shape)
#     np.save(var+'.npy',data)

#time variable查看，时间戳变换
# 看出是逐月数据
import datetime
time=nc.variables['valid_time'][:].data
# 使用带有时区信息的方法
date = datetime.datetime.fromtimestamp(time[0], datetime.timezone.utc)
print(date)
#查看longitude和 latitude这两个variable
lon=nc.variables['longitude'][:].data
lat=nc.variables['latitude'][:].data
print(lon[0],lat[0])

#查看数据切片
t2m=nc.variables['t2m'][:].data
#numpy数组切片，取数
t2m_timeseq=t2m[:,1,0]#取出某个格点所有时间的t2m值
t2m_timei=t2m[0,:,:]#取出某个时间点所有格点的t2m值
print(t2m_timei)

data=nc.variables['t2m'][:]
print(data.shape)
#d1=data[0,:,:].data##取出某个时刻的温度
#输出结果表明有132个时间序列，经度、纬度的取值有31、31个
#查看数据经纬度范围，经度0-360，其中0~180为西经0~180，180~360为东经0~180；纬度正为北纬，负为南纬
#格点分辨率为0.5度
long= nc.variables['longitude'][:]
lati= nc.variables['latitude'][:]
# 96.0 100.0 36.0 33.0
print(long[0],long[-1],lati[0],lati[-1])
print(long.shape,lati.shape)

#plt对某个时刻的全球温度作图。左半部分为西半球，右边是东半球
#选了某个时间点116作图
plt.contourf(long,lati,data[116,:,:]-273) #转为摄氏度
plt.colorbar()
# <matplotlib.colorbar.Colorbar at 0x2b48e65ebe0>
plt.show()