import os, xml.etree.ElementTree as ET

UNZIP_DIR = "eg_docs_epub_unzipped"  # your folder with META-INF/container.xml
CONTAINER = os.path.join(UNZIP_DIR, "META-INF", "container.xml")

if not os.path.exists(CONTAINER):
    raise FileNotFoundError(f"container.xml not found at {CONTAINER}")

# 1) Parse container.xml -> find OPF (package) full-path
tree = ET.parse(CONTAINER)
root = tree.getroot()
# Default namespace sometimes present; handle both
ns = {"c": "urn:oasis:names:tc:opendocument:xmlns:container"}
rootfiles = root.findall(".//{*}rootfile") or root.findall(".//c:rootfile", ns)
if not rootfiles:
    raise RuntimeError("No <rootfile> entries found in container.xml")

opf_rel_path = rootfiles[0].attrib.get("full-path")
if not opf_rel_path:
    raise RuntimeError("rootfile missing full-path attribute")

OPF_PATH = os.path.join(UNZIP_DIR, opf_rel_path)
CONTENT_ROOT = os.path.dirname(OPF_PATH)

print("OPF:", OPF_PATH)
print("CONTENT_ROOT:", CONTENT_ROOT)

# 2) (Optional) quick sanity: list a few XHTML/HTML files
html_files = []
for r, _, files in os.walk(CONTENT_ROOT):
    for fn in files:
        if fn.lower().endswith((".xhtml", ".html")):
            html_files.append(os.path.join(r, fn))
print(f"Found {len(html_files)} HTML/XHTML files; first 5:\n", "\n".join(html_files[:5]))

# 3) Load into LlamaIndex
from llama_index.core import SimpleDirectoryReader, VectorStoreIndex
from llama_index.readers.file import HTMLTagReader


docs = SimpleDirectoryReader(
    input_dir=CONTENT_ROOT,
    recursive=True,
    file_extractor={".xhtml": HTMLTagReader(), ".html": HTMLTagReader()}
).load_data()

print("Loaded docs:", len(docs))

# Optional: better chunking
from llama_index.core.node_parser import HierarchicalNodeParser
parser = HierarchicalNodeParser.from_defaults(chunk_sizes=[1200, 500])
nodes = parser.get_nodes_from_documents(docs)

index = VectorStoreIndex.from_documents(nodes)
query_engine = index.as_query_engine(similarity_top_k=5)
# resp = query_engine.query("How do I load a public hub JSON and specify genome?")
# print(resp)
