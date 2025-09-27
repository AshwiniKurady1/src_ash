import zipfile, os, shutil

epub_path = "../eg-readthedocs-io-en-latest.epub"      # <-- your file
out_dir   = "eg_docs_epub_unzipped"

if os.path.exists(out_dir):
    shutil.rmtree(out_dir)

with zipfile.ZipFile(epub_path, "r") as z:
    z.extractall(out_dir)

print("Unzipped to:", out_dir)