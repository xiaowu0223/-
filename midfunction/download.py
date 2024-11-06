# %%
# !/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
#######################################
# Script for LP DAAC Downloader
# Author: gyy
# Email: gyy@megcx.com
# Date: Created on Thu Sep 28 08:38:15 2022
# Version: 1.0
#######################################
"""

import os

# 建议挂代理，如Clash US节点，速度更快
# os.environ["http_proxy"] = "http://127.0.0.1:7890"
# os.environ["https_proxy"] = "http://127.0.0.1:7890"

from datetime import datetime, timedelta
from multiprocessing import Pool

import pandas as pd
import requests
from bs4 import BeautifulSoup
import os

# （需要修改）要下载的tile
tiles = "h25v05,h26v05".split(",")


def main(SUB_URL):
    # url para la descarga
    r_subfolder = requests.get(SUB_URL)
    # print(r_subfolder.text)
    # parser información
    soup_subfolder = BeautifulSoup(r_subfolder.text, "html.parser")

    for link_carpetas in soup_subfolder.find_all("a"):
        file_name = link_carpetas.get("href")
        remote_file = SUB_URL + "/" + file_name

        for tile in tiles:
            if tile in remote_file and "hdf" in remote_file:

                # （需要修改）下载到哪个文件夹
                dst_folder = "F:\modisdata\MOD09GQ\orihdf"

                dst_folder = os.path.join(dst_folder, tile)
                os.makedirs(dst_folder, exist_ok=True)
                dst_file = os.path.join(dst_folder, file_name)
                # print("dst_file", dst_file)
                # 判断是否下载完成，如果文件存在，且文件 > 2kb，不再重复下载
                if os.path.exists(dst_file) and os.path.getsize(dst_file) > 2048:
                    break

                print(remote_file)
                s = requests.session()
                s.keep_alive = False
                """
                非常重要！cookies _urs-gui_session 需要修改，有效期一般只有1天。文章末尾是修改方法
                https://zhuanlan.zhihu.com/p/585437107
                """
                cookies = {'_urs-gui_session': 'xxxdbc0exxxxxxxxxcd15f2d5xxxxx'}
                requests.DEFAULT_RETRIES = 5  # 增加重试连接次数

                response = requests.get(remote_file, cookies=cookies, timeout=300)
                with open(dst_file, "wb") as handle:
                    handle.write(response.content)
                    print("download_success", dst_file)
                    break

if __name__ == '__main__':
    # （需要修改）影像的起始和截止时间
    time_series = pd.date_range(start=datetime.strptime("2013-05-01", '%Y-%m-%d'),
                                end=datetime.strptime("2013-10-01", '%Y-%m-%d'), freq='d').to_list()

    # （需要修改）影像的下载地址，上图复制的链接
    url_list = ["https://e4ftl01.cr.usgs.gov/MOLT/MOD09GQ.061/" + datetime.strftime(t, '%Y.%m.%d') for t in time_series]
    # print(url_list)
    #
    # for url in url_list:
    #     main(url)
    pool = Pool(20)  # （按需求修改）根据电脑配置设置Pool，数字越大越快，但是可能会爆内存
    pool.map(main, url_list)