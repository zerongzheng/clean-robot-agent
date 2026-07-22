import os.path

from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from utils.config_handler import chroma_conf
from utils.path_tool import get_abs_path
from model.factory import embed_model
from utils.file_handler import txt_loader,pdf_loader,listdir_with_allowed_type,get_file_md5_hex
from utils.logger_handler import logger
from langchain_core.documents import Document

class VectorStoreService:
    def __init__(self):
        #向量数据库
        self.vector_store=Chroma(
            collection_name=chroma_conf["collection_name"],
            embedding_function=embed_model,
            persist_directory=get_abs_path(chroma_conf["persist_directory"]),
        )
        #文本分割器
        self.splitter=RecursiveCharacterTextSplitter(
            chunk_size=chroma_conf["chunk_size"],
            chunk_overlap=chroma_conf["chunk_overlap"],
            separators=chroma_conf["separators"],
            length_function=len
        )

    #获取检索器对象
    def get_retriever(self):
        return self.vector_store.as_retriever(search_kwargs={"k": chroma_conf["k"]})

    #加载文档到知识库
    def load_document(self):
        """
        从数据文件夹读取文件，转为向量并存入向量数据库中
        同时计算文件的md5去重
        :return:None
        """
        #检查传入的md5是否已经存在
        def check_md5_hex(md5_need_check:str):
            #先判断存储的md5文件是否存在
            if not os.path.exists(get_abs_path(chroma_conf["md5_hex_store"])):
                #创建文件
                open(get_abs_path(chroma_conf["md5_hex_store"]),'w',encoding='utf-8').close()
                #md5未被处理过
                return False

            with open(get_abs_path(chroma_conf["md5_hex_store"]),'r',encoding='utf-8') as f:
                for line in f.readlines():
                    if line.strip()==md5_need_check:
                        return True    #md5已处理过
                return False #md5未被处理

        #将传入的md5储存到md5文件中
        def save_md5_hex(md5_need_check:str):
            with open(get_abs_path(chroma_conf["md5_hex_store"]),'a',encoding='utf-8') as f:
                f.write(md5_need_check+ "\n")

        #将文件得到list[Document]
        def get_file_documents(file_path:str) -> list[Document]:
            #txt文档加载器
            if file_path.endswith(".txt"):
                return  txt_loader(file_path)
            #pdf文档加载器
            if file_path.endswith(".pdf"):
                return pdf_loader(file_path)
            else:
                return []

        #获取指定的数据data文件列表  元组——————chroma.yaml已配置好data路径
        files: tuple[str] =listdir_with_allowed_type(
            get_abs_path(chroma_conf["data_path"]),
            tuple(chroma_conf["allow_knowledge_file_type"])  #要转成元组
        )
        for file in files:
            #先将file文件内容转为md5
            file_md5=get_file_md5_hex(file)
            #判断md5去重 :   True：已被处理的文件
            if check_md5_hex(file_md5):
                logger.info(f"[加载知识库]该文件{file}已经存在于知识库内，跳过")
                continue

            #然后将文件内容转为文档,->list[Document]
            try:
                documents: list[Document] =get_file_documents(file)
                if not documents:
                    logger.warning(f"[加载知识库]{file}内没有有效文本内容，跳过")
                    continue
                #文档分割
                split_documents: list[Document] =self.splitter.split_documents(documents)
                if not split_documents:
                    logger.warning(f"[加载知识库]{file}分片后没有有效文本内容，跳过")
                    continue

                #将文档存入向量数据库中
                self.vector_store.add_documents(split_documents)
                # 最后保存这个处理好的文件的md5,避免重复加载
                save_md5_hex(file_md5)
                logger.info(f"[加载知识库]{file}内容加载成功")

            except Exception as e:
                #exc_info为True会记录详细的报错堆栈，如果为False仅记录报错信息本身
                logger.error(f"[加载知识库]{file}内容加载失败：{str(e)}",exc_info=True)
                continue

if __name__ == '__main__':
    vs = VectorStoreService()
    vs.load_document()
    retriever = vs.get_retriever()
    res=retriever.invoke("迷路")
    for chunk in res:
        print(chunk.page_content)
        print("="*20)









