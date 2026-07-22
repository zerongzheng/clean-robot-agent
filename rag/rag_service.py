from langchain_core.output_parsers import StrOutputParser
from rag.vector_store import VectorStoreService
from utils.prompts_loader import load_rag_prompts
from langchain_core.prompts import PromptTemplate
from langchain_core.documents import Document
from model.factory import chat_model

#打印提示词
def print_prompt(prompt):
    print("=" * 20)
    print(prompt.to_string())
    print("=" * 20)
    return prompt

#rag_summarize总结
#通过用户输入，来检索参考资料。得到（用户提问+参考资料）提交至大模型
class RagSummarizeService(object):
    def __init__(self):
        self.vector_store = VectorStoreService()
        self.retriever = self.vector_store.get_retriever()
        self.prompt_text = load_rag_prompts()
        self.prompt_template = PromptTemplate.from_template(self.prompt_text)
        self.model=chat_model
        self.chain=self._init_chain()

    def _init_chain(self):
        chain= self.prompt_template | print_prompt | self.model | StrOutputParser()
        return chain

    #根据用户的input来检索知识库，检索向量库的list[Document],得到匹配的list[Document]
    def retriever_docs(self,query:str) ->list[Document]:
        return self.retriever.invoke(query)

    #总结
    def rag_summarize(self,query:str)-> str:
        #检索知识库得到的参考资料
        context_docs=self.retriever_docs(query)    #list[Document]
        #拼接成字符串
        context=""
        counter=0
        for doc in context_docs:
            counter+=1
            context+=f"【参考资料{counter}】:参考资料:{doc.page_content} | 参考元数据{doc.metadata}\n"

        return self.chain.invoke(
            {
                "input":query,
                "context":context
            }
        )


if __name__ == '__main__':
    rag= RagSummarizeService()
    print(rag.rag_summarize("小户型适合什么扫地机器人"))


