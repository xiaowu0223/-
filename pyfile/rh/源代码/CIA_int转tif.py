import numpy as np
from osgeo import gdal
import numpy as np
from osgeo import gdal


# 依据BIL存储规则，按照存储完一行的所有波段再存储下一行，进行提取并存入数组。
def read_as_bil(dataarr,bands, rows, col):
    imgarr = np.zeros((bands,rows,col))
    for r in range(rows): #取出一行的所有波段
        start = r * col * bands
        end = start + col * bands
        arrtem = dataarr[start:end]
        for b in range(bands): #取出每个波段
            start2 = b * col
            end2 = start2 + col
            imgarr[b,r,:] = arrtem[start2:end2]  #存入数组对应位置
    return  imgarr

# 依据BSQ存储规则，按照存储完单波段整幅图像后再存储下一波段的存储方法进行提取并存入数组。
def read_as_bsq(dataarr,bands, rows, col):
    imgarr = np.zeros((bands,rows,col))
    for b in range(bands):              #取出每个波段
        start = b * rows * col
        end = start + rows * col
        arrtem = dataarr[start:end]
        for r in range(rows):           #一维数组按行取出，存入对应三维数组。
            start2 = r * col
            end2 = start2 + col
            imgarr[b,r,:] = arrtem[start2:end2]
    return  imgarr

# 依据BIP存储规则，按照一个像素所有波段进行存储完，再存储下一个像素所有波段的存储方法进行提取并存入数组。
def read_as_bip(dataarr,bands, rows, col):
    imgarr = np.zeros((bands,rows,col))
    for r in range(rows):               #按行列遍历每个像元
        for c in range(col):
            if r == 0 :
                pix = c
            else:
                pix = r * col + c
            start = pix * bands
            end = start + bands
            arrtem = dataarr[start:end] #从一维数组中取出每个像元的全波段元素（6个）
            for b in range(bands):
                imgarr[b,r,c] = arrtem[b] # 赋值给对应数组
    return  imgarr


import os
import numpy as np
from osgeo import gdal


def process_folder(folder_path):
    for root, dirs, files in os.walk(folder_path):
        # 创建一个空列表，用于存储要处理的文件路径
        file_paths = []
        for file_name in files:
            if file_name.endswith('.int'):
                file_path = os.path.join(root, file_name)
                file_paths.append(file_path)

        # 一次性处理批量文件
        if len(file_paths) > 0:
            process_files(file_paths)


def process_files(file_paths):
    for file_path in file_paths:
        # 读取二进制数据并转换成int16类型的数组
        f = open(file_path, 'rb')
        fint = np.fromfile(f, dtype=np.int16)

        # 数据提取
        bands, rows, col = 6, 2040, 1720
        imgarr = read_as_bsq(fint, bands, rows, col)

        # 将提取的数组存储为tif格式图像
        savedir = file_path.replace('.int', '.tif')
        datatype = gdal.GDT_UInt16
        bands, high, width = imgarr.shape
        driver = gdal.GetDriverByName("GTiff")
        datas = driver.Create(savedir, col, rows, bands, datatype)

        for i in range(bands):
            datas.GetRasterBand(i + 1).WriteArray(imgarr[i])
        del datas
        print("Saved successfully:", savedir)


# 指定要处理的文件夹路径
folder_path = r"C:\amy\Science\remote\Data-PUBLIC_CIA&&LGC\CIA\MODIS"


if __name__ =="__main__":
    process_folder(folder_path)