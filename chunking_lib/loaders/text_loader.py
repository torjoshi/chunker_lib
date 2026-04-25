from chunking_lib.loaders.base import BaseLoader


class TextLoader(BaseLoader):
    def load(self, path: str) -> str:
        with open(path, encoding="utf-8") as f:
            return f.read()
