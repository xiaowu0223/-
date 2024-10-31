# 二维散点图
from scipy import stats
import numpy as np
import matplotlib.pyplot as plt
from osgeo import gdal

# 读取数据
dataset = gdal.Open(r'C:\Science\remote\Data-PUBLIC_Red\L72002311_SZ_B432_30m.tif')
band = dataset.GetRasterBand(1)
p1 = band.ReadAsArray()
p1 = p1.flatten()

dataset1 = gdal.Open(r'C:\Science\remote\Data-PUBLIC_Red\MOD09_2002311_SZ_B214_250m_FSDAF4.tif')
band1 = dataset1.GetRasterBand(1)
p2 = band1.ReadAsArray()
p2 = p2.flatten()

# 计算数据最大值
max1 = np.max(p1)
max2 = np.max(p2)
max_final = max(max1, max2)

fig, ax = plt.subplots()
plt.scatter(p1, p2, alpha=0.5, s=3)  # 画散点图
# 设置坐标轴范围
plt.ylim([0, max_final])  # 设置坐标轴范围为0到最大值
plt.xlim([0, max_final])
plt.plot([0, max_final], [0, max_final], 'k--', lw=1.0)  # 绘制1:1线

# 对散点数据进行线性拟合 获取斜率 截距 R2
slope, intercept, r_value, p_value, std_err = stats.linregress(p1, p2)  # 斜率 截距 R2

# 画拟合线
X1 = np.arange(0, int(max_final), 100)
Y1 = np.array([intercept + slope * p1 for p1 in X1])
plt.plot(X1, Y1, 'y--', lw=1.0)

plt.rcParams['font.sans-serif'] = ['SimSun']  # 设置中文字符

plt.xlabel('Ground Truth', font={'size': 10})  # 横坐标轴标题
plt.ylabel('预测', font={'size': 10})  # 纵坐标轴标题

# 写入公式以及R2
plt.text(max_final * 0.05, max_final * 0.95, 'R$^2$=%s' % (np.around(r_value ** 2, 2)), fontsize=12)
plt.text(max_final * 0.05, max_final * 0.9, 'y=%s*x+%s' % (np.around(slope, 2), np.around(intercept, 2)), fontsize=12)

plt.title('标题', font={'size': 17})
# 设置没有上边框和右边框
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.savefig('存储位置', dpi=250)
plt.show()