import io
import json
import os
import sys
import tarfile
from pathlib import Path

os.chdir(sys.argv[1])
with tarfile.open(sys.argv[2], 'w') as archive:
    names = []
    for base, dirs, files in os.walk('.'):
        dirs[:] = [d for d in dirs if not d.startswith(('.', '@', '#'))
                   and d.lower() not in ('thumbs', 'thumbnails', 'res', 'search-data')]
        for name in files:
            path = Path(base) / name
            if name.startswith(('.', '@', '#')) or path.is_symlink() or not path.stat().st_size:
                continue
            if path.suffix.lower() in ('.html', '.htm', '.txt', '.md'):
                archive.add(path, arcname=path.as_posix())
            names.append(path.as_posix())
    data = json.dumps(names).encode()
    info = tarfile.TarInfo('.search-inventory')
    info.size = len(data)
    archive.addfile(info, io.BytesIO(data))
