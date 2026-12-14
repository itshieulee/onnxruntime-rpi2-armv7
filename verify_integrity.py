"""Check the extracted release bundle without importing ONNX Runtime."""
import hashlib
import json
from pathlib import Path

root=Path(__file__).resolve().parent
manifest=json.loads((root/'MANIFEST.json').read_text())
for name,expected in manifest['sha256'].items():
    path=(root/name).resolve()
    if not path.is_relative_to(root) or not path.is_file():raise SystemExit('Invalid/missing bundle path: '+name)
    if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:raise SystemExit('SHA-256 mismatch: '+name)
print('Bundle integrity: OK')
