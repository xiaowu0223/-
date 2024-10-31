# -*- coding: utf-8 -*-
from osgeo import gdal
import os
def convert_hdf_to_tiff(hdf_folder, tiff_folder, subdataset_index=0):
    """
    批量将HDF文件的指定子数据集转换为TIFF文件。
    参数：
    hdf_folder (str): 包含HDF文件的文件夹路径。
    tiff_folder (str): 存储TIFF文件的文件夹路径。
    subdataset_index (int): 要转换的子数据集的索引，默认为0，即第一个子数据集。
    """
    # 确保输出目录存在
    if not os.path.exists(tiff_folder):
        os.makedirs(tiff_folder)
    # 遍历输入目录中的所有文件
    for filename in os.listdir(hdf_folder):
        if filename.endswith('.hdf'):
            hdf_path = os.path.join(hdf_folder, filename)
            try:
                # 打开HDF文件
                hdf_file = gdal.Open(hdf_path)
                if hdf_file is None:
                    print(f"无法打开文件: {hdf_path}")
                    continue
                # 获取指定的子数据集
                hdf_subdataset = hdf_file.GetSubDatasets()[subdataset_index][0]
                hdf_dataset = gdal.Open(hdf_subdataset)
                if hdf_dataset is None:
                    print(f"无法打开子数据集: {hdf_subdataset}")
                    continue
                # 构建TIFF文件路径
                tiff_filename = filename.replace('.hdf', f'_sub{subdataset_index}.tif')
                tiff_path = os.path.join(tiff_folder, tiff_filename)
                # 创建TIFF文件
                driver = gdal.GetDriverByName('GTiff')
                tiff_file = driver.CreateCopy(tiff_path, hdf_dataset, strict=0)
                print(f"文件转换成功: {tiff_path}")
            except Exception as e:
                print(f"处理文件时发生错误: {filename}，错误信息: {e}")
            finally:
                # 关闭文件
                hdf_dataset = None
                hdf_file = None
                tiff_file = None
# 示例使用
hdf_folder = r'C:\Science\remote\Data-QILIAN_Intact'  # HDF文件所在的文件夹路径
tiff_folder = r'C:\Science\remote\Data-QILIAN_Intact\MODIS'  # 输出的TIFF文件所在的文件夹路径
convert_hdf_to_tiff(hdf_folder, tiff_folder)
