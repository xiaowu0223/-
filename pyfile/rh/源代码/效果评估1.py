from skimage import io
from skimage.metrics import structural_similarity as ssim
import numpy as np
import rasterio
def calculate_uiqi(img1, img2):
    N = img1.size

    # 计算均值
    img1_mean = np.mean(img1)
    img2_mean = np.mean(img2)

    # 计算标准差
    img1_std = np.std(img1)
    img2_std = np.std(img2)

    # 计算协方差
    covariance = np.mean((img1 - img1_mean) * (img2 - img2_mean))
    # 计算UIQI
    numerator = 4 * covariance * img1_mean * img2_mean
    denominator = (img1_std ** 2 + img2_std ** 2) * (img1_mean ** 2 + img2_mean ** 2)
    uiqi = numerator / denominator if denominator != 0 else 0
    return uiqi
# 加载图像
img1 = io.imread(r'C:\Science\remote\Result\LGC\pppppp.tif')
img2 = io.imread(r'C:\Science\remote\Data-PUBLIC_CIA&&LGC\LGC\LGC_Small\Landsat\20050403_TM.tif')
# 确保图像是灰度的或转换为灰度
if img1.ndim == 3:
    img1 = img1.mean(axis=2)
if img2.ndim == 3:
    img2 = img2.mean(axis=2)
# 将图像数据展平
img1_flattened = img1.flatten()
img2_flattened = img2.flatten()
# 计算相关系数
cc_matrix = np.corrcoef(img1_flattened, img2_flattened)
# 相关系数矩阵的[0, 1]或[1, 0]元素包含了两个图像间的相关系数
cc_value = cc_matrix[0, 1]
print(f"Correlation Coefficient (CC): {cc_value}")
# 计算SSIM
data_range = max(img1.max(), img2.max()) - min(img1.min(), img2.min())
ssim_index = ssim(img1, img2, win_size=11, multichannel=True, data_range=data_range)
print(f"SSIM: {ssim_index}")
uiqi_value = calculate_uiqi(img1, img2)
#通用质量指数
print(f"UIQI: {uiqi_value}")