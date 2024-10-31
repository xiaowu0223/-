import numpy as np
from PIL import Image
from scipy.interpolate import Rbf

def load_tiff_image(file_path):
    """加载TIFF图像并转换为numpy数组"""
    with Image.open(file_path) as img:
        img_array = np.array(img)
    return img_array
def thin_plate_spline_interpolation(source_points, target_points, image):
    """使用薄板样条插值对图像进行变形"""
    # 将源点和目标点分解为x和y坐标
    src_x, src_y = source_points[:, 0], source_points[:, 1]
    tgt_x, tgt_y = target_points[:, 0], target_points[:, 1]

    # 创建径向基函数插值器
    rbfi_x = Rbf(src_x, src_y, tgt_x, function='thin-plate')
    rbfi_y = Rbf(src_x, src_y, tgt_y, function='thin-plate')

    # 获取图像尺寸并创建网格
    height, width = image.shape[:2]
    grid_x, grid_y = np.meshgrid(np.arange(width), np.arange(height))
    # 计算插值后的坐标
    map_x = rbfi_x(grid_x, grid_y)
    map_y = rbfi_y(grid_x, grid_y)
    # 创建输出图像
    output_image = np.zeros_like(image)
    # 对每个像素进行插值
    for i in range(height):
        for j in range(width):
            src_j = int(np.clip(map_x[i, j], 0, width - 1))
            src_i = int(np.clip(map_y[i, j], 0, height - 1))
            output_image[i, j] = image[src_i, src_j]
    return output_image
# 示例：加载图像并设置控制点
image_path = r'C:\Science\remote\Result\CIA\1.tif'
image = load_tiff_image(image_path)
source_points = np.array([[0, 0], [0, 100], [100, 0], [100, 100]])
target_points = np.array([[0, 0], [0, 120], [120, 0], [120, 120]])
# 应用薄板样条插值
transformed_image = thin_plate_spline_interpolation(source_points, target_points, image)
# 保存结果
output_image = Image.fromarray(transformed_image)
output_image.save(r'C:\Science\remote\Result\CIA\2.tif')