import rasterio
import numpy as np
from skimage.metrics import structural_similarity as compare_ssim
from skimage.metrics import peak_signal_noise_ratio as compare_psnr
def calculate_metrics(image1_path, image2_path):
    with rasterio.open(image1_path) as src1:
        with rasterio.open(image2_path) as src2:
            # Read the data from both files.
            data1 = src1.read()
            data2 = src2.read()
            # Calculate the absolute difference (ADD).
            add = np.abs(data1 - data2)
            print("AAD差值为：{}".format(add.mean()/10000))
            # Calculate the root-mean-square error (RMSE).
            rmse = np.sqrt(np.mean((data1 - data2) ** 2))
            print("RMSE值为：{}".format(rmse.mean()/10000))
            # Calculate the volume of the difference (VOE).
            voe = np.sum(add) / np.sum(data1)
            print("VOE值为：{}".format(voe.mean()/100))
            # Calculate the ERGAS value.
            ergas = rmse / np.sqrt(np.mean(data1))
            print("ERGAS值为：{}".format(ergas.mean()/100))
            # Calculate the structural similarity index (SSIM).
            #ssim = compare_ssim(data1, data2, channel_axis=3)
            #print("SSIM值为：{}".format(ssim))
    return add.mean(), rmse.mean(), voe.mean(), ergas.mean()
q = calculate_metrics(r'C:\Science\remote\Result\LGC\pppppp.tif',
                      r"C:\Science\remote\Data-PUBLIC_CIA&&LGC\LGC\LGC_Small\Landsat\20050403_TM.tif")
