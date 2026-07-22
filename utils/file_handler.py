"""
文件处理工具
"""
import hashlib
import os
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader,TextLoader

from utils.logger_handler import logger

#获取文件的md5十六进制字符串，md5用于判断去重
def get_file_md5_hex(file_path:str):
    #判断文件路径是否存在
    if not os.path.exists(file_path):
        logger.error(f"[md5计算]文件{file_path}不存在")
        return None
    #判断该路径是否为文件
    if not os.path.isfile(file_path):
        logger.error(f"[md5计算]路径{file_path}不是文件")
        return None
    #创建md5对象
    md5_obj=hashlib.md5()
    chunk_size=4096     #4KB分片，避免文件过大爆内存
    try:
        with open(file_path, 'rb') as f:     #必须二进制读取
            while chunk:=f.read(chunk_size) :    #先赋值在循环计算 chunk=f.read(chunk_size)  再存入md5
                md5_obj.update(chunk)

            md5_hex=md5_obj.hexdigest()
            return md5_hex
    except Exception as e:
        logger.error(f"计算文件{file_path}md5失败，{str(e)}")
        return None

#获取指定文件夹内的文件列表   传入（文件路径，指定读取的文件类型的元组）
def listdir_with_allowed_type(dir_path:str, allowed_types: tuple[str]) ->tuple[str]:
    files=[]
    #判断所给路径是否为文件夹
    if not os.path.isdir(dir_path):
        logger.error(f"[listdir_with_allowed_type]{dir_path}不是文件夹")
        return tuple()

    for f in os.listdir(dir_path):
        #判断文件类型是否为需要的
        if f.endswith(allowed_types):
            files.append(os.path.join(dir_path, f))

    return tuple(files)

#pdf加载器,将文件内容转换为list[Document]
def pdf_loader(file_path:str, passwd=None) ->list[Document]:
    return PyPDFLoader(file_path,passwd).load()
#txt加载器  ->list[Document]
def txt_loader(file_path:str) -> list[Document]:
    return TextLoader(file_path,encoding="utf-8").load()