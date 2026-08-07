from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document

# def load_pdf(file_path: str) -> list[Document]:
#     """
#     Load a PDF and return a list of LangChain Document objects.

#     Args:
#         file_path (str): Path to the PDF file.

#     Returns:
#         List[Document]: Extracted document pages with metadata.
#     """

#     loader = PyPDFLoader(file_path)
#     documents = loader.load()

#     return documents


def load_pdf(file_path):

    loader = PyPDFLoader(file_path)

    documents = loader.load()

    print(documents[0].metadata)

    return documents