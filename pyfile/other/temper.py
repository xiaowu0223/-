import os
import time

import numpy as np
from osgeo import gdal


def cut(tifFloder, saveFloder, shpFile):
    tifNameList = os.listdir(tifFloder)

    for i in range(len(tifNameList)):

        filename, txt = os.path.splitext(tifNameList[i])

        if txt == '.tif':
            tifPath = tifFloder + os.sep + tifNameList[i]
            outName = saveFloder + os.sep + filename +'_fvc'+ txt
            cut_ds = gdal.Warp(outName, tifPath,
                               cutlineDSName=shpFile,
                               cropToCutline=True,
                               # srcNodata=-2,
                               dstNodata=np.nan)
            print('{filename} deal end '.format(filename=outName))
            del cut_ds
# 裁剪
start = time.time()
cut(r'D:\modisdata\MOD09GA\8\re_8',
    r'D:\1\re_1\8',
    # r'F:\data\shpfile\maduo_outline.shp')
    # r'F:\data\shpfile\maduo_nullwater.shp')
    # r'D:\rh\shpfile\maduo_jv.shp')
    r'D:\三江源shp\三江源国家公园界线矢量数据集\园区边界矢量数据\黄河源园区.shp')
