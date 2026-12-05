from pathlib import Path

def get_tree(folder_path:str, _prefix="") -> str:
    dir_path = Path(folder_path)

    try:
        contents = sorted(dir_path.iterdir(), key=lambda x: (x.is_file(), x.name.lower()))
    except PermissionError:
        return _prefix + "└── [Access denied]"
      
    pointers = ["├── "] * (len(contents) - 1) + ["└── "] if contents else []

    paths:list[str] = []
    for pointer, path in zip(pointers, contents):
        name = f"[Folder] {path.name}" if path.is_dir() else f"[File] {path.name}"
      
        paths.append(_prefix + pointer + name)
      
        if path.is_dir():
            extension = "│   " if pointer == "├── " else "    "
            paths.append(get_tree(str(path), _prefix=_prefix + extension))
          
    return "\n".join(paths)
