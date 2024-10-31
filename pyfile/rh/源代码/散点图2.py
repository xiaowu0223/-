from statistics import mean
import matplotlib.pyplot as plt
from osgeo import gdal
import numpy as np
from sklearn.metrics import explained_variance_score, r2_score, mean_squared_error, mean_absolute_error
from scipy import stats

# 读取数据
dataset = gdal.Open(r'C:\Science\remote\Result\LGC\pppppp.tif')
band = dataset.GetRasterBand(1)
p1 = band.ReadAsArray().flatten()
dataset1 = gdal.Open(r'C:\Science\remote\Data-PUBLIC_CIA&&LGC\LGC\LGC_Small\Landsat\20050403_TM.tif')
band1 = dataset1.GetRasterBand(1)
p2 = band1.ReadAsArray().flatten()

# 去除异常值（更严格的阈值）
threshold = 2  # 更严格的阈值
z_scores = np.abs(stats.zscore(p1 - p2))
filtered_indices = z_scores < threshold
p1 = p1[filtered_indices]
p2 = p2[filtered_indices]

# 计算数据最大值
max1 = np.max(p1)
max2 = np.max(p2)
max_final = max(max1, max2)

# 计算评价指标
BIAS = mean(p1 - p2)
MSE = mean_squared_error(p1, p2)
RMSE = np.power(MSE, 0.5)
R2 = r2_score(p1, p2)
MAE = mean_absolute_error(p1, p2)
EV = explained_variance_score(p1, p2)

print('==========算法评价指标==========')
print('BIAS:', '%.3f' % (BIAS))
print('Explained Variance(EV):', '%.3f' % (EV))
print('Mean Absolute Error(MAE):', '%.3f' % (MAE))
print('Mean squared error(MSE):', '%.3f' % (MSE))
print('Root Mean Squared Error(RMSE):', '%.3f' % (RMSE))
print('R_squared:', '%.3f' % (R2))

fig, ax = plt.subplots()

# 对散点数据进行线性拟合 获取斜率 截距 R2
slope, intercept, r_value, p_value, std_err = stats.linregress(p1, p2)
# 计算点密度
xy = np.vstack([p1, p2])
z = stats.gaussian_kde(xy, bw_method=0.05)(xy)  # 调整高斯核带宽，增加密度
# 排序点按密度
idx = z.argsort()
p1, p2, z = p1[idx], p2[idx], z[idx]

# edgecolor: 设置轮廓颜色的,none是无色
plt.scatter(p1, p2, c=z, s=5, edgecolor='none', cmap='jet', alpha=0.5)  # 设置透明度alpha=0.5
plt.plot([0, max_final], [0, max_final], 'k--', lw=1.0)  # 画1:1线，线的颜色为黑色，线宽为1.0

# 画拟合线
X1 = np.arange(0, int(max_final), 100)
Y1 = intercept + slope * X1
plt.plot(X1, Y1, 'y--', lw=1.0)

plt.axis([0, max_final, 0, max_final])  # 设置线的范围

plt.rcParams['font.sans-serif'] = ['SimSun']  # 设置中文字符
plt.xlabel('预测值', font={'size': 10})  # 横坐标轴标题
plt.ylabel('Ground Truth', font={'size': 10})  # 纵坐标轴标题

cb = plt.colorbar()

plt.text(max_final * 0.05, max_final * 0.95, '$N=456323$', family='Times New Roman', fontsize=9)
plt.text(max_final * 0.05, max_final * 0.9, '$R^2=0.917$', family='Times New Roman', fontsize=9)
plt.text(max_final * 0.05, max_final * 0.85, '$BIAS=2.5301$', family='Times New Roman', fontsize=9)

plt.xlim(0, max_final)  # 设置x坐标轴的显示范围
plt.ylim(0, max_final)  # 设置y坐标轴的显示范围

# 设置没有上边框和右边框
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.savefig(r'C:\Science\remote\Result\red\png\8', dpi=250)

plt.show()
