# import os
#
# import numpy as np
# from scipy.signal import savgol_filter
# from PIL import Image
#
#
# # 加载TIFF图像并转换为NumPy数组
# def load_tiff_image(path):
#     with Image.open(path) as img:
#         img_array = np.array(img)
#     return img_array
#
#
# # 保存NumPy数组为TIFF图像
# def save_tiff_image(array, path):
#     img = Image.fromarray(array)
#     img.save(path)
#
#
# # 应用Savitzky-Golay滤波器
# def apply_savgol_filter(image_array, window_length=5, polyorder=2):
#     # 确保窗口长度是奇数
#     if window_length % 2 == 0:
#         window_length += 1
#     # 对每个通道（如果是多通道图像）
#     if len(image_array.shape) == 3:
#         return np.stack(
#             [savgol_filter(channel, window_length, polyorder) for channel in image_array.transpose(2, 0, 1)], axis=2)
#     else:
#         return savgol_filter(image_array, window_length, polyorder)
#
#
# # 主函数
# def fun(input_path, output_path):
#     # 加载图像
#     image_array = load_tiff_image(input_path)
#
#     # 应用Savitzky-Golay滤波
#     smoothed_image_array = apply_savgol_filter(image_array, window_length=11, polyorder=2)
#
#     # 保存处理后的图像
#     save_tiff_image(smoothed_image_array, output_path)
#     print(f"Smoothed image saved to {output_path}")
#
#
# if __name__ == "__main__":
#     # input_path = 'D:\modisdata\MOD09GA/re_6/2013-08-04_ndvi.tif'
#     # output_path = 'D:\modisdata\MOD09GA/re_8\output_smoothed.tiff'
#     #
#     # fun(input_path, output_path)
#
#     inputpath = r'D:\modisdata\MOD09GA\data\re_7'
#     outputpath = r'D:\modisdata\MOD09GA\data\re_8'
#     tifPaths = os.listdir(inputpath)  # 遍历整个文件夹下文件夹的名字  并返回一个列表
#     inputFiles = []
#     for path in tifPaths:
#         print(path)
#         fun(inputpath + '/' + path, outputpath + '/' + path)
import os
import numpy as np
import rasterio
from scipy.signal import savgol_filter

# 加载TIFF图像并转换为NumPy数组
def load_tiff_image(path):
    with rasterio.open(path) as src:
        img_array = src.read()
        metadata = src.meta.copy()  # 复制元数据
    return img_array, metadata

# 保存NumPy数组为TIFF图像
def save_tiff_image(array, metadata, path):
    # 更新 metadata 为目标图像的格式
    metadata.update({
        'count': array.shape[0],  # 通道数
        'dtype': array.dtype,     # 数据类型
        'height': array.shape[1], # 高度
        'width': array.shape[2]   # 宽度
    })

    # 打开 TIFF 文件并写入
    with rasterio.open(
        path,
        'w',
        driver='GTiff',
        height=metadata['height'],
        width=metadata['width'],
        count=metadata['count'],
        dtype=metadata['dtype'],
        crs=metadata.get('crs'),  # 确保 crs 存在
        transform=metadata.get('transform')  # 确保 transform 存在
    ) as dst:
        dst.write(array)

# 应用Savitzky-Golay滤波器
def apply_savgol_filter(image_array, window_length=5, polyorder=2):
    # 确保窗口长度是奇数
    if window_length % 2 == 0:
        window_length += 1
    # 对每个通道（如果是多通道图像）
    if len(image_array.shape) == 3:
        return np.stack(
            [savgol_filter(channel, window_length, polyorder, mode='nearest') for channel in image_array], axis=0)
    else:
        return savgol_filter(image_array, window_length, polyorder, mode='nearest')

# 主函数
def fun(input_path, output_path):
    # 加载图像
    image_array, metadata = load_tiff_image(input_path)

    # 应用Savitzky-Golay滤波
    smoothed_image_array = apply_savgol_filter(image_array, window_length=11, polyorder=2)

    # 保存处理后的图像
    save_tiff_image(smoothed_image_array, metadata, output_path)
    print(f"Smoothed image saved to {output_path}")

if __name__ == "__main__":
    inputpath = r'D:\modisdata\MOD09GA\7\re_8'
    outputpath = r'D:\modisdata\MOD09GA\7\re_9\1'
    tifPaths = os.listdir(inputpath)  # 遍历整个文件夹下文件夹的名字  并返回一个列表

    for path in tifPaths:
        if path.lower().endswith('.tif') or path.lower().endswith('.tiff'):
            input_file = os.path.join(inputpath, path)
            output_file = os.path.join(outputpath, path)
            fun(input_file, output_file)