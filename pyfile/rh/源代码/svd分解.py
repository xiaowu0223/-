import tifffile as tiff
file_path = 'C:\\Science\\remote\\Algorithm-GANSTFM_test\\data1\\refs\\20040705_TM.tif'
img = tiff.imread(file_path)
print(img.shape)  # 打印图像的形状，通常是高度、宽度[, 和通道数]
