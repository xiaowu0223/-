# # coding=utf-8
# import numpy as np
# from sklearn import metrics
#
# # MAPE和SMAPE需要自己实现
# def mape(y_true, y_pred):
#     return np.mean(np.abs((y_pred - y_true) / y_true)) * 100
#
# def smape(y_true, y_pred):
#     return 2.0 * np.mean(np.abs(y_pred - y_true) / (np.abs(y_pred) + np.abs(y_true))) * 100
#
# y_true = np.array([1.0, 5.0, 4.0, 3.0, 2.0, 5.0, -3.0])
# y_pred = np.array([1.0, 4.5, 3.5, 5.0, 8.0, 4.5, 1.0])
#
# # MSE
# print(metrics.mean_squared_error(y_true, y_pred))  # 8.107142857142858
# # RMSE
# print(np.sqrt(metrics.mean_squared_error(y_true, y_pred)))  # 2.847304489713536
# # MAE
# print(metrics.mean_absolute_error(y_true, y_pred))  # 1.9285714285714286
# # MAPE
# print(mape(y_true, y_pred))  # 76.07142857142858，即76%
# # SMAPE
# print(smape(y_true, y_pred))  # 57.76942355889724，即58%

import numpy as np
from PIL import Image
from sklearn import metrics

# 自定义MAPE和SMAPE函数
def mape_image(image_true, image_pred, epsilon=1e-8):
    denominator = np.abs(image_true) + epsilon
    return np.mean(np.abs((image_pred - image_true) / denominator)) * 100

def smape_image(image_true, image_pred, epsilon=1e-8):
    denominator = np.abs(image_true) + np.abs(image_pred) + epsilon
    return 2.0 * np.mean(np.abs(image_pred - image_true) / denominator) * 100

# 加载真实图像和预测图像
def load_image(path):
    img = Image.open(path)
    img = img.convert('L')
image_true = load_image('')
image_pred = load_image('')
# MSE
mse = metrics.mean_squared_error(image_true.flatten(), image_pred.flatten())
print("MSE:", mse)  # 输出: 8.107142857142858

# RMSE
rmse = np.sqrt(mse)
print("RMSE:", rmse)  # 输出: 2.847304489713536

# MAE
mae = metrics.mean_absolute_error(image_true.flatten(), image_pred.flatten())
print("MAE:", mae)  # 输出: 1.9285714285714286

# MAPE
mape_val = mape_image(image_true, image_pred)
print("MAPE:", mape_val)  # 输出: 76.07142857142858，即76%

# SMAPE
smape_val = smape_image(image_true, image_pred)
print("SMAPE:", smape_val)  # 输出: 57.76942355889724，即58%
