"""
日志管理器logger
"""
import logging
import os
from utils.path_tool import get_project_root,get_abs_path
from datetime import datetime

#获取日志存储的绝对路径
LOG_ROOT=get_abs_path("logs")
#确保存储日志的文件夹存在
os.makedirs(LOG_ROOT,exist_ok=True)

#日志格式配置
DEFAULT_LOG_FORMAT=logging.Formatter(
    "%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s"
)

def get_logger(
        name: str ="agent",
        console_level=logging.INFO,
        file_level=logging.DEBUG,
        log_file=None   
) -> logging.Logger:
    #得到日志管理器对象
    logger=logging.getLogger(name)
    #配置级别
    logger.setLevel(logging.DEBUG)
    #避免重复添加Handler
    if logger.handlers:
        return logger

    #控制台handler
    console_handler=logging.StreamHandler()
    console_handler.setLevel(console_level)
    console_handler.setFormatter(DEFAULT_LOG_FORMAT)
    #添加控制台handler到logger
    logger.addHandler(console_handler)

    #文件handler(log_file)
    # 日志文件的存储路径
    if not log_file:  #如果外部没有传路径
        log_file=os.path.join(LOG_ROOT,f"{name}_{datetime.now().strftime('%Y%m%d')}.log")

    file_handler=logging.FileHandler(log_file,encoding="utf-8")
    file_handler.setLevel(file_level)
    file_handler.setFormatter(DEFAULT_LOG_FORMAT)
    #添加文件handler到logger
    logger.addHandler(file_handler)

    return logger

#快捷获取日志器
logger=get_logger()

if __name__ == '__main__':
    logger.info("信息日志")
    logger.error("错误日志")
    logger.warning("警告日志")
    logger.debug("调试日志")


