import os
import numpy as np
from osgeo import gdal


def load_tif(file_path):
    dataset = gdal.Open(file_path)
    band = dataset.GetRasterBand(1)  # 假设我们只处理单个波段
    data = band.ReadAsArray()
    return data, dataset


def save_tif(data, template_dataset, output_file):
    driver = gdal.GetDriverByName('GTiff')
    out_dataset = driver.Create(output_file, data.shape[1], data.shape[0], 1, gdal.GDT_UInt16)
    out_dataset.SetGeoTransform(template_dataset.GetGeoTransform())
    out_dataset.SetProjection(template_dataset.GetProjection())
    out_band = out_dataset.GetRasterBand(1)
    out_band.WriteArray(data)
    out_dataset.FlushCache()
    del out_dataset


def max_value_composite(folder1, folder2, output_folder):
    # 获取文件夹中的文件列表并排序
    files1 = sorted(os.listdir(folder1))
    files2 = sorted(os.listdir(folder2))

    if len(files1) != len(files2):
        raise ValueError("两个文件夹中的文件数量不一致")

    # 创建输出文件夹
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    for file1, file2 in zip(files1, files2):
        file_path1 = os.path.join(folder1, file1)
        file_path2 = os.path.join(folder2, file2)

        # 加载数据
        data1, dataset1 = load_tif(file_path1)
        data2, _ = load_tif(file_path2)

        # 最大值合成
        composite = np.maximum(data1, data2)

        # 保存结果
        output_file = os.path.join(output_folder, file1)
        save_tif(composite, dataset1, output_file)
        print(f"Saved {output_file}")


# 指定文件夹路径
folder1 = r'F:\modisdata\MOD09GQ\re_4\h25v05\red'
folder2 = r'F:\modisdata\MOD09GQ\re_4\h26v05\red'
output_folder = r'F:\modisdata\MOD09GQ\re_5\red'

# 执行最大值合成
max_value_composite(folder1, folder2, output_folder)