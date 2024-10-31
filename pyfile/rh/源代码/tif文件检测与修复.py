from osgeo import gdal
# 输入和输出文件路径
input_file = r'C:\Science\remote\Result\CIA\1.tif'
output_file = r'C:\Science\remote\Result\CIA\Rasdf.tif'
# 打开原始 TIF 文件
dataset = gdal.Open(input_file)
# 检查文件是否成功打开
if dataset is None:
    print("文件无法打开，请检查文件路径和文件完整性。")
else:
    print("文件成功打开。")
    # 尝试转换文件
    driver = gdal.GetDriverByName('GTiff')
    output_dataset = driver.CreateCopy(output_file, dataset, 0)
    # 关闭数据集
    dataset = None
    output_dataset = None
    print(f"转换完成，输出文件保存在：{output_file}")
