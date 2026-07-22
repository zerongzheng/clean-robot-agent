"""
为整个工程提供统一的绝对路径
"""
import os

def get_project_root() ->str:
    """
    获取工程所在的根目录
    :return:字符串根目录
    """
    #当前文件的绝对路径
    current_path=os.path.abspath(__file__)
    #当前文件的上一级目录(文件夹) 路径
    current_path=os.path.dirname(current_path)
    #获取工程的根目录
    project_root=os.path.dirname(current_path)
    return project_root

def get_abs_path(relative_path:str)->str :
    """
    获得该文件的绝对路径
    :param relative_path:传递文件的相对路径
    :return: 该文件的绝对路径 
    """
    project_root=get_project_root()
    abs_path=os.path.join(project_root,relative_path)
    return abs_path