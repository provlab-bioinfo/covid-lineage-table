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
        return self.data["sha"]

    @property
    def text(self):
        return base64.b64decode(self.data["content"]).decode("utf-8")

    @classmethod
    def from_url(cls, url):
        r = requests.get(url)
        if (r.status_code != 200):
            Exception(f"Error {r.status_code}. Please check download source.\n{r}")
        if len(r.content) == 0:
            Exception(f"No content in the downloaded file. Please check download source.\n{r}")
        if not r.text.strip():
            Exception(f"File is empty or contains only whitespace. Please check download source.\n{r}")
        
        data = r.json()

        if not data["sha"]:
            Exception(f"No SHA in the download. Please check download source.\n{r}")

        return cls(data)

    def diff(self, text):
        differ = Differ()
        result = differ.compare(text.splitlines(), self.text.splitlines())
        return [l for l in result if l.startswith("+ ") and l != "+ "]
