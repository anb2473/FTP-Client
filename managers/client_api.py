import socket
import json
import struct

class InvalidResolutionException(Exception):
    def __init__(self, message):
        super().__init__(message)

class UnknownException(Exception):
    def __init__(self, message):
        super().__init__(message)

class ClientAPI:
    def __init__(self, SERVER_IP, SERVER_PORT):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.connect((SERVER_IP, SERVER_PORT))
        print(f"Connection established with remote at {SERVER_IP}:{SERVER_PORT}")

    def load_resolution(self):
        data = self.sock.recv(1024)
        status_code_bytes = data[:2]
        status_code = struct.unpack('>H', status_code_bytes)[0]

        message = data[2:].decode('utf-8')

        return status_code, json.loads(message)

    def get_resource(self, endpoint):
        print(f"GET request for remote resource (endpoint: {endpoint})")
        self.sock.sendall(json.dumps({
            "req": "GET",
            "body": {
                "rel_endpoint": endpoint.lstrip("/"),
            }
        }).encode("utf-8"))

        status_code, message = self.load_resolution()
        if status_code == 1:
            raise Exception(json.dumps(message))

        content = message.get("content")
        if content is None:
            raise InvalidResolutionException("Invalid resolution in GET request (no content)")

        metadata = message.get("metadata")
        if metadata is None:
            raise InvalidResolutionException("Invalid resolution in GET request (no metadata)")

        return content, metadata

    def push_resource(self, endpoint, content):
        print(f"PUSH request to remote endpoint (endpoint: {endpoint}, content: {content})")
        self.sock.sendall(json.dumps({
            "req": "PUSH",
            "body": {
                "rel_endpoint": endpoint,
                "content": content
            }
        }).encode("utf-8"))

        status_code, message = self.load_resolution()
        if status_code == 1:
            raise Exception(json.dumps(message))

        return message

    def cmp_resource(self, endpoint, metadata, hash):
        print(f"CMP request for remote resource (endpoint: {endpoint}, metadata: {metadata}, hash: {hash})")
        self.sock.sendall(json.dumps({
            "req": "CMP",
            "body": {
                "rel_endpoint": endpoint.lstrip("/"),
                "metadata": metadata,
                "hash": hash
            }
        }).encode("utf-8"))

        status_code, message = self.load_resolution()
        if status_code == 1:
            raise Exception(json.dumps(message))

        return message

    def delete_resource(self, endpoint):
        print(f"DELETE request for remote resource (endpoint: {endpoint})")
        self.sock.sendall(json.dumps({
            "req": "DELETE",
            "body": {
                "rel_endpoint": endpoint
            }
        }).encode("utf-8"))

        status_code, message = self.load_resolution()
        if status_code == 1:
            raise Exception(json.dumps(message))

        return message

    def fetch(self):
        print(f"FETCH request for remote root")
        self.sock.sendall(json.dumps({
            "req": "FETCH",
            "body": {}
        }).encode("utf-8"))

        status_code, message = self.load_resolution()
        if status_code == 1:
            raise Exception(json.dumps(message))

        return message
