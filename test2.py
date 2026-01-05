
from config import *
from pathlib import Path
from managers.client_api import ClientAPI
from managers.local_manager import LocalManager

def get_root():
    root_path = Path(ROOT_PATH).resolve()
    root_path.mkdir(parents=True, exist_ok=True)
    return root_path

def package_err(err):
    err_name = type(err).__name__
    err_message = str(err)
    attributes = vars(err)

    return {
            "err_name": err_name,
            "err_message": err_message,
            "attributes": str(attributes),
        }

def test():
    root_path = get_root()
    client = ClientAPI(SERVER_IP, SERVER_PORT)
    local = LocalManager(client, root_path)

    try:
        client.push_resource("/whatever.txt", "Some random data")
    except Exception as e:
        raise
        print(package_err(e)) 

if __name__ == "__main__":
    test()
