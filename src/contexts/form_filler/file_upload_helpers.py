import os
import tempfile
import time
from contextlib import contextmanager

import requests


@contextmanager
def download_to_temp_file(url: str, filename):
    """
    Downloads a file from the URL to a temp location, so it can be used for uploading
    """

    with tempfile.TemporaryDirectory() as temp_dir:
        response = requests.get(url)
        response.raise_for_status()
        file_path = os.path.join(temp_dir, filename)
        with open(file_path, "wb") as f:
            f.write(response.content)
        yield file_path


def upload_file(file_input, url, name):
    """Uploads a file by downloading a temp file first."""
    with download_to_temp_file(url, name) as file_path:
        file_input.set_input_files(file_path)
        time.sleep(2)
