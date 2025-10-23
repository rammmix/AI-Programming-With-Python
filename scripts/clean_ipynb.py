#!/usr/bin/env python3
import os
import sys
import json

HEAVY_METADATA_KEYS = {
    'widgets', 'widget_state', 'signature', 'varInspector', 'toc',
}

CELL_META_KEYS_TO_REMOVE = {'collapsed', 'scrolled', 'execution', 'jupyter', 'outputId'}


def clean_notebook_file(path: str) -> bool:
    try:
        with open(path, 'r', encoding='utf-8') as f:
            nb = json.load(f)
    except Exception as e:
        # Skip files that aren't valid JSON ipynb
        return False

    changed = False

    # Clean cells
    cells = nb.get('cells') or []
    for cell in cells:
        if cell.get('cell_type') == 'code':
            if cell.get('outputs'):
                cell['outputs'] = []
                changed = True
            if cell.get('execution_count') is not None:
                cell['execution_count'] = None
                changed = True
        # Trim noisy metadata
        md = cell.get('metadata') or {}
        removed = False
        for k in list(md.keys()):
            if k in CELL_META_KEYS_TO_REMOVE:
                md.pop(k, None)
                removed = True
        if removed:
            cell['metadata'] = md
            changed = True

    # Clean top-level metadata
    md = nb.get('metadata') or {}
    removed = False
    for k in list(md.keys()):
        if k in HEAVY_METADATA_KEYS:
            md.pop(k, None)
            removed = True
    if removed:
        nb['metadata'] = md
        changed = True

    if changed:
        # Minify JSON to reduce file size
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(nb, f, ensure_ascii=False, separators=(',', ':'))
    return changed


ess_processed = 0


def main(root: str) -> int:
    cleaned = 0
    for dirpath, dirnames, filenames in os.walk(root):
        if '.git' in dirpath:
            continue
        for name in filenames:
            if name.endswith('.ipynb'):
                nb_path = os.path.join(dirpath, name)
                if clean_notebook_file(nb_path):
                    cleaned += 1
                    print(f"cleaned {nb_path}")
    print(f"Done. Cleaned {cleaned} notebooks.")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
