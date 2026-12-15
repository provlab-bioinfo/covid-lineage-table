from dataclasses import dataclass
from difflib import Differ
from pathlib import Path
import requests
import base64


@dataclass
class File:
    data: dict

    @property
    def sha(self):
        if "sha" not in self.data:
            raise Exception(f"No SHA in the file. Please check file.\n{self.data}")
        return self.data["sha"]

    @property
    def text(self):
        return base64.b64decode(self.data["content"]).decode("utf-8")

    @classmethod
    def from_url(cls, url):
        r = requests.get(url)
        if (r.status_code != 200):
            raise Exception(f"Error {r.status_code}. Please check download source.\n{r.text}")
        if len(r.content) == 0:
            raise Exception(f"No content in the downloaded file. Please check download source.\n{r.text}")
        if not r.text.strip():
            raise Exception(f"File is empty or contains only whitespace. Please check download source.\n{r.text}")
        
        data = r.json()

        if "sha" not in data:
            raise Exception(f"No SHA in the download. Please check download source.\n{r.text}")

        return cls(data)

    def diff(self, text):
        differ = Differ()
        result = differ.compare(text.splitlines(), self.text.splitlines())
        return [l for l in result if l.startswith("+ ") and l != "+ "]
