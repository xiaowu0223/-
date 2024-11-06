# import os
# import numpy as np
# from osgeo import gdal
#
#
# def load_tif(file_path):
#     dataset = gdal.Open(file_path)
#     band = dataset.GetRasterBand(1)  # 假设我们只处理单个波段
#     data = band.ReadAsArray()
#     return data, dataset
#
#
# def save_tif(data, template_dataset, output_file):
#     driver = gdal.GetDriverByName('GTiff')
#     out_dataset = driver.Create(output_file, data.shape[1], data.shape[0], 1, gdal.GDT_UInt16)
#     out_dataset.SetGeoTransform(template_dataset.GetGeoTransform())
#     out_dataset.SetProjection(template_dataset.GetProjection())
#     out_band = out_dataset.GetRasterBand(1)
#     out_band.WriteArray(data)
#     out_dataset.FlushCache()
#     del out_dataset
#
#
# def max_value_composite(folder1, folder2, output_folder):
#     # 获取文件夹中的文件列表并排序
#     files1 = sorted(os.listdir(folder1))
#     files2 = sorted(os.listdir(folder2))
#
#     if len(files1) != len(files2):
#         raise ValueError("两个文件夹中的文件数量不一致")
#
#     # 创建输出文件夹
#     if not os.path.exists(output_folder):
#         os.makedirs(output_folder)
#
#     for file1, file2 in zip(files1, files2):
#         file_path1 = os.path.join(folder1, file1)
#         file_path2 = os.path.join(folder2, file2)
#
#         # 加载数据
#         data1, dataset1 = load_tif(file_path1)
#         data2, _ = load_tif(file_path2)
#
#         # 最大值合成
#         composite = np.maximum(data1, data2)
#
#         # 保存结果
#         output_file = os.path.join(output_folder, file1)
#         save_tif(composite, dataset1, output_file)
#         print(f"Saved {output_file}")
#
#
# # 指定文件夹路径
# folder1 = r'F:\modisdata\MOD09GQ\re_4\h25v05\red'
# folder2 = r'F:\modisdata\MOD09GQ\re_4\h26v05\red'
# output_folder = r'F:\modisdata\MOD09GQ\re_5\red'
#
# # 执行最大值合成
# max_value_composite(folder1, folder2, output_folder)

import os
import numpy as np
import rasterio

def get_date_from_filename(filename):
    # 假设文件名格式为 'YYYY-MM-DD_cut_cal_rep.tif'
    date_str = filename.split('_')[0]
    return int(date_str.replace('-', ''))

def group_files_by_year_month(files):
    # 按年份和月份分组文件
    grouped_files = {}
    for file in files:
        date = get_date_from_filename(file)
        year_month = f"{date // 10000:04d}-{(date % 10000) // 100:02d}"
        if year_month not in grouped_files:
            grouped_files[year_month] = []
        grouped_files[year_month].append(file)
    return grouped_files

def calculate_mvc_for_period(files, period_start, period_end):
    # 计算给定日期范围内的MVC
    max_value = None
    for file in files:
        date = get_date_from_filename(file)
        if period_start <= date % 10000 <= period_end:
            with rasterio.open(file) as src:
                data = src.read(1)
                if max_value is None:
                    max_value = data
                else:
                    max_value = np.maximum(max_value, data)
    return max_value

def save_mvc(mvc_data, output_path, reference_file):
    # 使用参考文件的元数据保存MVC结果
    with rasterio.open(reference_file) as src:
        meta = src.meta.copy()
    meta.update(dtype=rasterio.float32)

    with rasterio.open(output_path, 'w', **meta) as dst:
        dst.write(mvc_data.astype(rasterio.float32), 1)

def process_ndvi_data(input_folder, output_folder):
    files = [os.path.join(input_folder, f) for f in os.listdir(input_folder) if f.endswith('.tif')]
    grouped_files = group_files_by_year_month(files)

    for year_month, files in grouped_files.items():
        year, month = year_month.split('-')
        periods = [(1, 10), (11, 20), (21, 31)]
        for start, end in periods:
            mvc_data = calculate_mvc_for_period(files, int(f"{year}{month}{start:02d}"), int(f"{year}{month}{end:02d}"))
            if mvc_data is not None:
                output_file = os.path.join(output_folder, f"mvc_{year_month}_{start:02d}-{end:02d}.tif")
                save_mvc(mvc_data, output_file, files[0])  # 使用第一个文件作为参考文件

if __name__ == "__main__":
    input_folder = 'path/to/your/input/folder'  # 输入文件夹路径
    output_folder = 'path/to/your/output/folder'  # 输出文件夹路径
    os.makedirs(output_folder, exist_ok=True)
    process_ndvi_data(input_folder, output_folder)