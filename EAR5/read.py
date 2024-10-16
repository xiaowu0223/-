import datetime

import netCDF4 as nc
import numpy as np
import pandas as pd

#数据读入
ncData=nc.Dataset(r'D:\process\pycharm\project\test01\files\test01.nc')

print(ncData.variables.keys())

#取出各variable的数据看看,数据格式为numpy数组
for var in ncData.variables.keys():
    data=ncData.variables[var][:].data
    print(var,data.shape)
#     np.save(var+'.npy',data)

# 打开nc文件
with nc.Dataset(r'D:\process\pycharm\project\test01\files\test01.nc') as ds:
    var = ds.variables['t2m'][:]  # 此处把xxx换位要提取的要素标签
    # 定义经纬度范围 96.0 100.0 36.0 33.0
    lon_min, lon_max = 96, 100
    lat_min, lat_max = 33, 36
    print(var)

    # 将数据转换为DataFrame
    df = pd.DataFrame(var)

    # 添加转换后的时间列
    time = ncData.variables['valid_time'][:].data
    date=[]
    # 使用带有时区信息的方法
    for i in range(len(time)):
        date.append(datetime.datetime.fromtimestamp(time[i], datetime.timezone.utc))
    df['time'] = date


    # 导出数据
    df.to_csv('output.csv', index=False)