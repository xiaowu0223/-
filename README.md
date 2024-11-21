# vegetation_cover

## 介绍
**基于不同融合算法的黄河源区植被覆盖度时空变化及驱动因素分析**

---
## 内容
### analyse
*不同气象因子与植被覆盖度的相关性分析*
* correlation 多元逐步回归分析
* standardization 多因子回归分析，数据为年平均/累计，ndvi数据为7、8月平均值
### EAR5
*可用于插值处理，得到结果重分类后使用地理探测器探究不同气象因子对植被覆盖度的影响力。由于研究区属于高原气候且多山等，插值结果精度较差，暂放弃地理探测器方法
11.15补：由于数据与实际误差依然较大暂时放弃，后续可能用于毕业论文对比分析*
* netCDF4TOexcel.py:netCDF4数据提取整理至excel表格
* read/test:了解netCDF4数据内容的一些尝试
* yearly_averages:处理得到的年平均气象数据
### files
*使用到的部分数据，包括研究区shp文件、气象数据等*
### midfunction
*用于处理遥感数据的方法，包括四种融合算法、遥感图像预处理、气象数据处理等文件*
* landpre.py:landsat数据处理，提取波段计算ndvi并保存。
* download.py:modis数据下载，速度太慢未使用；在NASA Earthdata搜索数据（本人只有在使用流量的时候才能搜索成功，可能是因为校园网网速原因？）后使用IDM批量下载更快。
* hdf2tif.py:modis数据批处理，包括波段提取、定标、重投影、剪裁拼接、ndvi计算等，原代码来自网络（已记不清地址），根据自己需要修改对应参数等。
* meanNdvi.py:计算气象站点周围平均ndvi值作为该样点一定时间段内的固定ndvi
* meanNdvi_M.py:批量计算
* ndvi2MVCten.py:ndvi按10天时间单位合成MVC最大值，用于去除噪声、云量等影响。
* dataTenDay.py:气象数据处理，以10天为单位
* dataYearly.py:气象数据处理，以年为单位
* R2.py:计算皮尔逊相关系数
* R2_M.py:批量计算相关系数及对应p值
* test：修改对应代码时先修改test,数据正确后copy至对应代码文件。

