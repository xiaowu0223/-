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
*可用于插值处理，得到结果重分类后使用地理探测器探究不同气象因子对植被覆盖度的影响力。由于研究区属于高原气候且多山等，插值结果精度较差，暂放弃地理探测器方法*
* netCDF4TOexcel.py:netCDF4数据提取整理至excel表格
* read/test:了解netCDF4数据内容的一些尝试
* yearly_averages:处理得到的年平均气象数据
### files
*使用到的部分数据，包括研究区shp文件、气象数据等*
### midfunction
*用于处理遥感数据的方法，包括四种融合算法、遥感图像预处理、气象数据处理等文件*
* single.py:单条遥感数据处理用到的一些方法，包括modis/landsat
* batch_processing.py:遥感数据批处理用到的方法