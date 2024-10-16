from netCDF4 import Dataset
import numpy as np
import os
import pandas as pd
import xarray as xr
#
# path = r'D:\process\pycharm\project\test01\files\test01.nc'
# dst = Dataset(path, mode='r', format="netCDF4")
#
# # 查看nc文件中包含了什么
# print(dst)
# print('---------------------------------------------------------')
# # 查看nc文件有哪些变量
# print(dst.variables.keys())
# print('--------------------------------------------------------')
# # 查看nc文件中变量的属性名称
# print(dst.variables.keys())
# for i in dst.variables.keys():
#     print('%s: %s' % (i, dst.variables[i].ncattrs()))
# print('--------------------------------------------------------')
# # 查看nc文件中变量的属性的具体信息
# print(dst.variables.keys())
# for i in dst.variables.keys():
#     print(dst.variables[i])
#     print('\n')
# print('-------------------------------------------------------')
#
# # 获取维度的sizes信息，获得索引范围
# for i in dst.dimensions.keys():
#     print('%s_sizes: %s' % (i, dst.dimensions[i].size))
# print('------------------------------------------------------')
# # 循环提取数据
# # for i in dst.variables.keys():
# #     if i not in dst.dimensions.keys():

# 读取NetCDF文件
file_path = r'D:\process\pycharm\project\test01\files\test01.nc'
ds = xr.open_dataset(file_path)

# 将时间转换为Pandas的DatetimeIndex
ds['valid_time'] = pd.to_datetime(ds['valid_time'].values)

# 单位转换
# 温度从开尔文 (K) 转换为摄氏度 (°C)
ds['t2m'] = ds['t2m'] - 273.15

# 降水从米 (m) 转换为毫米 (mm)
ds['tp'] = ds['tp'] * 1000

# 计算年平均值
yearly_avg_t2m = ds['t2m'].groupby(ds.valid_time.dt.year).mean(dim='valid_time')
yearly_avg_tp = ds['tp'].groupby(ds.valid_time.dt.year).mean(dim='valid_time')

# 创建输出目录
output_dir = 'yearly_averages'
os.makedirs(output_dir, exist_ok=True)

# 遍历年份，分别保存每个年份的数据到Excel
for year in yearly_avg_t2m.year.values:
    # 获取特定年份的数据
    df_t2m = yearly_avg_t2m.sel(year=year).to_dataframe(name='t2m').reset_index()
    df_tp = yearly_avg_tp.sel(year=year).to_dataframe(name='tp').reset_index()

    # 合并两个DataFrame
    df = pd.merge(df_t2m, df_tp, on=['latitude', 'longitude'])

    # 保存到Excel
    output_file = os.path.join(output_dir, f'{year}_averages.xlsx')
    df.to_excel(output_file, index=False)

    print(f"年份 {year} 的平均值已保存到 {output_file}")

print("所有年份的数据已保存完成")
