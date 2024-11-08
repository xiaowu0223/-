import os
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import pandas as pd
from multiprocessing import Pool
from tqdm import tqdm

# 建议挂代理，如Clash US节点，速度更快
# os.environ["http_proxy"] = "http://127.0.0.1:7890"
# os.environ["https_proxy"] = "http://127.0.0.1:7890"

# （需要修改）要下载的tile
tiles = "h25v05,h26v05".split(",")


def main(SUB_URL):
    # 获取子文件夹页面内容
    r_subfolder = requests.get(SUB_URL)
    # 解析HTML文档
    soup_subfolder = BeautifulSoup(r_subfolder.text, "html.parser")

    for link_carpetas in soup_subfolder.find_all("a"):
        file_name = link_carpetas.get("href")
        remote_file = SUB_URL + "/" + file_name

        for tile in tiles:
            if tile in remote_file and "hdf" in remote_file:
                # （需要修改）下载到哪个文件夹
                dst_folder = "F:\\modisdata\\MOD09GQ\\orihdf"  # 注意这里使用双反斜杠或原始字符串r'F:\modisdata\MOD09GQ\orihdf'
                dst_folder = os.path.join(dst_folder, tile)
                os.makedirs(dst_folder, exist_ok=True)
                dst_file = os.path.join(dst_folder, file_name)

                # 判断是否下载完成，如果文件存在，且文件 > 2kb，不再重复下载
                if os.path.exists(dst_file) and os.path.getsize(dst_file) > 2048:
                    break

                print(f"Starting to download: {file_name}")
                s = requests.session()
                s.keep_alive = False
                """
                非常重要！cookies _urs-gui_session 需要修改，有效期一般只有1天。文章末尾是修改方法
                https://zhuanlan.zhihu.com/p/585437107
                """
                cookies = {'_urs-gui_session': 'a8ad5ddcc99c728f5ab1662365b426d0'}
                requests.DEFAULT_RETRIES = 5  # 增加重试连接次数

                response = requests.get(remote_file, cookies=cookies, stream=True, timeout=300)

                total_size_in_bytes = int(response.headers.get('content-length', 0))
                block_size = 1024  # 1 Kibibyte
                progress_bar = tqdm(total=total_size_in_bytes, unit='iB', unit_scale=True, desc=file_name)

                with open(dst_file, "wb") as handle:
                    for data in response.iter_content(block_size):
                        progress_bar.update(len(data))
                        handle.write(data)
                progress_bar.close()
                if total_size_in_bytes != 0 and progress_bar.n != total_size_in_bytes:
                    print("ERROR, something went wrong")

                print(f"Downloaded successfully: {file_name}")
                break


if __name__ == '__main__':
    # （需要修改）影像的起始和截止时间
    time_series = pd.date_range(start=datetime.strptime("2013-05-01", '%Y-%m-%d'),
                                end=datetime.strptime("2013-10-01", '%Y-%m-%d'), freq='d').to_list()

    # （需要修改）影像的下载地址，上图复制的链接
    url_list = ["https://e4ftl01.cr.usgs.gov/MOLT/MOD09GQ.061/" + datetime.strftime(t, '%Y.%m.%d') for t in time_series]

    pool = Pool(20)  # （按需求修改）根据电脑配置设置Pool，数字越大越快，但是可能会爆内存
    pool.map(main, url_list)