import os
from llama_index.core import SimpleDirectoryReader, VectorStoreIndex
from llama_index.readers.file import HTMLTagReader
from llama_index.core.node_parser import HierarchicalNodeParser
from llama_index.core.schema import MetadataMode

docs = SimpleDirectoryReader(
    input_dir="eg_docs_epub_unzipped",
    recursive=True,
    file_extractor={".xhtml": HTMLTagReader(), ".html": HTMLTagReader()}
).load_data()

print("Docs loaded:", len(docs))

# Chunk so each node aligns with sections (improves retrieval)
parser = HierarchicalNodeParser.from_defaults(
    chunk_sizes=[1200, 500]  # tune for your use case
)
nodes = parser.get_nodes_from_documents(docs)

# Optional: normalize metadata (keep path as “source”, title in “doc_title”)
for n in nodes:
    src = n.metadata.get("file_path") or n.metadata.get("source")
    if src:
        n.metadata["source"] = src
    if "title" in n.metadata:
        n.metadata["doc_title"] = n.metadata["title"]

index = VectorStoreIndex.from_documents(nodes)
query_engine = index.as_query_engine(similarity_top_k=5)

resp = query_engine.query("How do I load a public hub JSON and specify genome?")
print(resp)