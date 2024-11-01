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
* single.py:单条遥感数据处理，包括modis/landsat
* batch_processing.py:遥感数据批处理

## 一些问题
* 大部分库都是直接使用conda install -c conda-forge 库名 安装
* gdal直接安装似乎不支持HDF格式数据读取，然而本人一开始装gdal库的时候遇到了各种问题，最后似乎是安装的whl文件并且幸运地那个直接读取HDF文件，导致后期在其他电脑上直接安装gdal最新版本后才发现这个问题，且没有记录来源，所以暂时不能提供直接的解决办法。
* 讨厌装环境（。