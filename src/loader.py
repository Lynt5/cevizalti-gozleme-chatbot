from pathlib import Path
import os
folder = Path(__file__).parent.parent / "data"
def load_documents(folder):
    documents = []
    for name in os.listdir(folder):
        path = os.path.join(folder, name)
        if os.path.isfile(path):
            with open(path, "r", encoding="utf-8") as f:
                documents.append({"source": name, "text": f.read()})
    return documents

if __name__ == "__main__":
    documents = load_documents(folder)
    for d in documents:
        print(d["source"], len(d["text"]))