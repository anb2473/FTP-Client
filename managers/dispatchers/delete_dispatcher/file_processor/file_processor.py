from status import Status

class FileProcessor:
    def __init__(self, path, rel_endpoint, root_path):
        self.path = path
        self.rel_endpoint = rel_endpoint
        self.root_path = root_path

    def process(self):
        return Status()
