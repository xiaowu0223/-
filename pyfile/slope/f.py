from scipy.stats import f                        #导入f
m=1                                              #设置第一个自由度
n=9                                             #设置第二个自由度
alpha=0.01                                       #设置alpha
fc=f.isf(q=alpha, dfn=m, dfd=n)                   #单侧右分位点，也是用到的临界值
print(fc)
#下面是输出表格csv的代码
alpha=0.05
# for i in range(1, 201):
#     print(i, end="")
#     for j in range(1, 201):
#         fc = f.isf(q=alpha, dfn=j, dfd=i)
#         print(",%.3f" % fc, end="")
#     print()
