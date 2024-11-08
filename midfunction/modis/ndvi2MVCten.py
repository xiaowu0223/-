import os
import numpy as np
import rasterio

def get_date_from_filename(filename):
    # 假设文件名格式为 '2020-07-01_ndvi.tif'
    date_str = filename.split('_')[0]
    return int(date_str.replace('-', ''))

def group_files_by_year_month(files):
    # 按年份和月份分组文件
    grouped_files = {}
    for file in files:
        # 获取文件名，去除路径
        basename = os.path.basename(file)
        date = get_date_from_filename(basename)
        year_month = f"{date // 10000:04d}-{(date % 10000) // 100:02d}"
        if year_month not in grouped_files:
            grouped_files[year_month] = []
        grouped_files[year_month].append(file)
    return grouped_files

def calculate_mvc_for_period(files, period_start, period_end):
    print(f"Processing period {period_start} to {period_end}")
    max_value = None
    for file in files:
        # 获取文件名，去除路径
        basename = os.path.basename(file)
        date = get_date_from_filename(basename)
        if period_start <= date <= period_end:
            with rasterio.open(file) as src:
                data = src.read(1)
                if max_value is None:
                    max_value = data
                else:
                    max_value = np.maximum(max_value, data)
    if max_value is None:
        print(f"No valid files found in period {period_start} to {period_end}")
    return max_value

def save_mvc(mvc_data, output_path, reference_file):
    # 使用参考文件的元数据保存MVC结果
    with rasterio.open(reference_file) as src:
        meta = src.meta.copy()
    meta.update(dtype=rasterio.float32)

    with rasterio.open(output_path, 'w', **meta) as dst:
        dst.write(mvc_data.astype(rasterio.float32), 1)
    print(f"Saved MVC to {output_path}")

def process_ndvi_data(input_folder, output_folder):
    files = [os.path.join(input_folder, f) for f in os.listdir(input_folder) if f.endswith('.tif')]
    grouped_files = group_files_by_year_month(files)

    for year_month, files in grouped_files.items():
        year, month = year_month.split('-')
        periods = [(1, 10), (11, 20), (21, 31)]
        for start, end in periods:
            period_start = int(f"{year}{month}{start:02d}")
            period_end = int(f"{year}{month}{end:02d}")
            mvc_data = calculate_mvc_for_period(files, period_start, period_end)
            if mvc_data is not None:
                output_file = os.path.join(output_folder, f"mvc_{year_month}_{start:02d}-{end:02d}.tif")
                save_mvc(mvc_data, output_file, files[0])  # 使用第一个文件作为参考文件

if __name__ == "__main__":
    input_folder = r'F:\modisdata\MOD09GQ\re_5\ndvi'  # 输入文件夹路径
    output_folder = r'F:\modisdata\MOD09GQ\re_5\ndviMVCten'  # 输出文件夹路径
    os.makedirs(output_folder, exist_ok=True)
    process_ndvi_data(input_folder, output_folder)