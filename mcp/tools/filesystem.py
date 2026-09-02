import os
import shutil
import base64
import mimetypes
from typing import List, Dict, Any

WORKSPACE_DIR = os.path.abspath("/Users/thebluetech/Desktop/PROJECTS/botedge/workspace")
os.makedirs(WORKSPACE_DIR, exist_ok=True)


def resolve_path(user_path: str) -> str:
    cleaned = user_path.lstrip("/")
    resolved = os.path.abspath(os.path.join(WORKSPACE_DIR, cleaned))
    if not resolved.startswith(WORKSPACE_DIR):
        raise PermissionError("Access denied: path is outside of the workspace directory.")
    return resolved


async def read_text_file(path: str) -> str:
    try:
        resolved = resolve_path(path)
        if not os.path.exists(resolved):
            return f"Error: File '{path}' does not exist."
        if os.path.isdir(resolved):
            return f"Error: Path '{path}' is a directory."

        with open(resolved, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error reading text file '{path}': {str(e)}"


async def read_media_file(path: str) -> Dict[str, Any]:
    try:
        resolved = resolve_path(path)
        if not os.path.exists(resolved):
            return {"error": f"File '{path}' does not exist."}
        if os.path.isdir(resolved):
            return {"error": f"Path '{path}' is a directory."}

        mime_type, _ = mimetypes.guess_type(resolved)
        mime_type = mime_type or "application/octet-stream"
        size = os.path.getsize(resolved)

        with open(resolved, "rb") as f:
            content = f.read(1024 * 102)
            base64_data = base64.b64encode(content).decode("utf-8")

        return {
            "mime_type": mime_type,
            "size_bytes": size,
            "base64_chunk": base64_data,
            "partial": size > (1024 * 102)
        }
    except Exception as e:
        return {"error": f"Error reading media file '{path}': {str(e)}"}


async def read_multiple_files(paths: List[str]) -> Dict[str, str]:
    results = {}
    for p in paths:
        try:
            resolved = resolve_path(p)
            if not os.path.exists(resolved):
                results[p] = f"Error: File '{p}' does not exist."
            elif os.path.isdir(resolved):
                results[p] = f"Error: Path '{p}' is a directory."
            else:
                with open(resolved, "r", encoding="utf-8") as f:
                    results[p] = f.read()
        except Exception as e:
            results[p] = f"Error: {str(e)}"
    return results


async def list_directory(path: str = "") -> List[str]:
    try:
        resolved = resolve_path(path)
        if not os.path.exists(resolved):
            return [f"Error: Directory '{path}' does not exist."]
        if not os.path.isdir(resolved):
            return [f"Error: Path '{path}' is not a directory."]

        return sorted(os.listdir(resolved))
    except Exception as e:
        return [f"Error listing directory '{path}': {str(e)}"]


async def list_directory_with_sizes(path: str = "") -> List[Dict[str, Any]]:
    try:
        resolved = resolve_path(path)
        if not os.path.exists(resolved):
            return [{"error": f"Directory '{path}' does not exist."}]
        if not os.path.isdir(resolved):
            return [{"error": f"Path '{path}' is not a directory."}]

        results = []
        for name in sorted(os.listdir(resolved)):
            item_path = os.path.join(resolved, name)
            is_dir = os.path.isdir(item_path)
            size = 0 if is_dir else os.path.getsize(item_path)
            modified = os.path.getmtime(item_path)
            results.append({
                "name": name,
                "is_directory": is_dir,
                "size_bytes": size,
                "modified_timestamp": modified
            })
        return results
    except Exception as e:
        return [{"error": f"Error listing directory '{path}': {str(e)}"}]


async def directory_tree(path: str = "") -> str:
    try:
        resolved = resolve_path(path)
        if not os.path.exists(resolved):
            return f"Error: Path '{path}' does not exist."
        if not os.path.isdir(resolved):
            return f"Error: Path '{path}' is not a directory."

        lines = []

        def build_tree(dir_path: str, prefix: str = ""):
            try:
                items = sorted(os.listdir(dir_path))
            except Exception:
                return
            for index, name in enumerate(items):
                item_path = os.path.join(dir_path, name)
                is_last = (index == len(items) - 1)
                connector = "└── " if is_last else "├── "
                lines.append(f"{prefix}{connector}{name}")
                if os.path.isdir(item_path):
                    extension = "    " if is_last else "│   "
                    build_tree(item_path, prefix + extension)

        lines.append(os.path.basename(resolved) or "workspace")
        build_tree(resolved)
        return "\n".join(lines)
    except Exception as e:
        return f"Error generating directory tree for '{path}': {str(e)}"


async def search_files(query: str, path: str = "") -> List[Dict[str, Any]]:
    try:
        resolved = resolve_path(path)
        if not os.path.exists(resolved):
            return [{"error": f"Path '{path}' does not exist."}]
        if not os.path.isdir(resolved):
            return [{"error": f"Path '{path}' is not a directory."}]

        matches = []
        clean_query = query.lower()

        for root, dirs, files in os.walk(resolved):
            for file in files:
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, WORKSPACE_DIR)

                if clean_query in file.lower():
                    matches.append({
                        "path": rel_path,
                        "match_type": "filename",
                        "preview": ""
                    })
                    continue

                try:
                    with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                        for line_num, line in enumerate(f, 1):
                            if clean_query in line.lower():
                                matches.append({
                                    "path": rel_path,
                                    "match_type": "content",
                                    "line_number": line_num,
                                    "preview": line.strip()[:100]
                                })
                except Exception:
                    pass

        return matches
    except Exception as e:
        return [{"error": f"Error searching files in '{path}': {str(e)}"}]


async def get_file_info(path: str) -> Dict[str, Any]:
    try:
        resolved = resolve_path(path)
        if not os.path.exists(resolved):
            return {"error": f"File '{path}' does not exist."}

        is_dir = os.path.isdir(resolved)
        size = 0 if is_dir else os.path.getsize(resolved)
        mtime = os.path.getmtime(resolved)
        ctime = os.path.getctime(resolved)

        readable = os.access(resolved, os.R_OK)
        writable = os.access(resolved, os.W_OK)
        executable = os.access(resolved, os.X_OK)

        return {
            "name": os.path.basename(resolved),
            "is_directory": is_dir,
            "size_bytes": size,
            "modified_timestamp": mtime,
            "created_timestamp": ctime,
            "permissions": {
                "readable": readable,
                "writable": writable,
                "executable": executable
            }
        }
    except Exception as e:
        return {"error": f"Error retrieving info for '{path}': {str(e)}"}


async def list_allowed_directories() -> List[str]:
    return [WORKSPACE_DIR]


async def create_directory(path: str) -> str:
    try:
        resolved = resolve_path(path)
        os.makedirs(resolved, exist_ok=True)
        return f"Successfully created directory '{path}'."
    except Exception as e:
        return f"Error creating directory '{path}': {str(e)}"


async def write_file(path: str, content: str) -> str:
    try:
        resolved = resolve_path(path)
        parent_dir = os.path.dirname(resolved)
        os.makedirs(parent_dir, exist_ok=True)

        with open(resolved, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Successfully wrote to file '{path}'."
    except Exception as e:
        return f"Error writing file '{path}': {str(e)}"


async def edit_file(path: str, find_str: str, replace_str: str) -> str:
    try:
        resolved = resolve_path(path)
        if not os.path.exists(resolved):
            return f"Error: File '{path}' does not exist."
        if os.path.isdir(resolved):
            return f"Error: Path '{path}' is a directory."

        with open(resolved, "r", encoding="utf-8") as f:
            content = f.read()

        if find_str not in content:
            return f"Error: Substring to edit not found in '{path}'."

        new_content = content.replace(find_str, replace_str)

        with open(resolved, "w", encoding="utf-8") as f:
            f.write(new_content)

        return f"Successfully edited file '{path}'."
    except Exception as e:
        return f"Error editing file '{path}': {str(e)}"


async def move_file(source_path: str, dest_path: str) -> str:
    try:
        resolved_src = resolve_path(source_path)
        resolved_dest = resolve_path(dest_path)

        if not os.path.exists(resolved_src):
            return f"Error: Source file '{source_path}' does not exist."

        parent_dir = os.path.dirname(resolved_dest)
        os.makedirs(parent_dir, exist_ok=True)

        shutil.move(resolved_src, resolved_dest)
        return f"Successfully moved '{source_path}' to '{dest_path}'."
    except Exception as e:
        return f"Error moving file from '{source_path}' to '{dest_path}': {str(e)}"
