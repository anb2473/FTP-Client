from pathlib import Path
from .dispatchers.get_dispatcher.get_dispatcher import GetDispatcher
from .dispatchers.fetch_dispatcher.fetch_dispatcher import FetchDispatcher
from .dispatchers.delete_dispatcher.delete_dispatcher import DeleteDispatcher
from .dispatchers.push_dispatcher.push_dispatcher import PushDispatcher

STATUS_SYNCED = 10
STATUS_LOCAL_AHEAD = 11
STATUS_REMOTE_AHEAD = 12
STATUS_DIVERGED = 13
STATUS_UNRELATED = 14

class LocalManager:
    def __init__(self, client, root_path):
        self.client = client
        self.root_path = root_path

    def delete_resource(self, endpoint):
        print(f"DELETE request for local resource (endpoint: {endpoint})")
        dispatcher = DeleteDispatcher(self.root_path)
        return dispatcher.execute({
            "rel_endpoint": endpoint.lstrip("/")
        })

    def get_resource(self, endpoint):
        print(f"DELETE request for local resource (endpoint: {endpoint})")
        dispatcher = GetDispatcher(self.root_path)
        return dispatcher.execute({
            "rel_endpoint": endpoint.lstrip("/")
        })

    def fetch(self):
        print(f"FETCH request for local root")
        dispatcher = FetchDispatcher(self.root_path)
        return dispatcher.execute({})

    def push_resource(self, endpoint, content):
        print(f"PUSH request to local endpoint (endpoint: {endpoint}, content: {content})")
        dispatcher = PushDispatcher(self.root_path)
        return dispatcher.execute({
            "rel_endpoint": endpoint.lstrip("/"),
            "content": content
        })

    def compare_file(self, base_endpoint, name, remote_content, local_resource, hash):
        print("Comparing local file against remote (endpoint: {base_endpoint}/{name})")
        status = self.client.cmp_resource(base_endpoint + f"/{name}", local_resource.get("metadata"), hash)

        if status == STATUS_REMOTE_AHEAD:
            self.push_resource(base_endpoint + f"/{name}", remote_content)
        elif status == STATUS_LOCAL_AHEAD:
            self.client.push_resource(base_endpoint + f"/{name}", remote_content)
        elif status == STATUS_DIVERGED:
            return STATUS_DIVERGED
        elif status == STATUS_UNRELATED:
            return STATUS_UNRELATED
        return STATUS_SYNCED

    def compare_dir(self, schedular, base_endpoint, remote_dir_contents, local_dir_contents):
        print(f"Comparing local dir against remote (endpoint: {base_endpoint})")
        for name in remote_dir_contents:
            obj = remote_dir_contents.get(name)
            # dict type object is a directory
            if type(obj) is dict:
                remote_subdir_contents, remote_subdir_metadata = self.client.get_resource(base_endpoint)
                if not local_dir_contents.__contains__(name):
                    self.push_resource(base_endpoint + f"/{name}", "")
                    self.compare_dir(schedular, base_endpoint + f"/{name}", remote_subdir_contents, {})
                    continue

                local_subdir_contents = self.get_resource(base_endpoint + f"/{name}")
                self.compare_dir(schedular, base_endpoint + f"/{name}", remote_subdir_contents, local_subdir_contents)
                    
            # otherwise type of object is str (hash), and obj represents a file
            else:
                remote_content, remote_metadata = self.client.get_resource(base_endpoint + f"/{name}")
                # automatically pull new files
                if not local_dir_contents.__contains__(name):
                    self.push_resource(base_endpoint + f"/{name}", remote_content)
                    continue

                local_resource = self.get_resource(base_endpoint + f"/{name}")
                status = self.compare_file(base_endpoint, name, remote_content, local_resource, obj)
                if status != STATUS_UNRELATED: # schedule endpoint for manual review
                    schedular[base_endpoint + f"/{name}"] = status

    def compare_root(self):
        print("Comparing local root to remote root")
        print("Fetching remote file tree")
        remote_file_tree = self.client.fetch()
        print(f"Fetched remote file tree (file tree: {remote_file_tree})")
        print("Fetching local file tree")
        local_file_tree = self.fetch().get("root")
        print(f"Fetched local file tree (file tree: {local_file_tree})")

        schedular = {}
        self.compare_dir(schedular, "", remote_file_tree, local_file_tree)

        return schedular
