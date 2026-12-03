"""Adds the form-root show/hide rule to the compiled rjsf.json (run after every compile).

The Photographic Annex section shows only when File Types is empty or includes Photos:
the annex is photos only, and the run skips it otherwise.

shortcut: wt-compiler can't emit root if/then yet (rjsf-overrides only sets keys under
properties, $defs and uiSchema); delete this script and its recompile.sh /
regenerate_rjsf.sh calls once it can, and move the rule into spec.yaml. The rule can't
sit inside Attachments: Ecoscope renders a task's Advanced fields as a second copy of
the task schema, which duplicates or drops fields added by a task-level if/then.

Usage: python3 dev/add_root_rules.py <path to rjsf.json>
"""

import json
import sys

ANNEX = "report_options"  # the Photographic Annex section (a top-level task, see spec.yaml)
PHOTOS_SELECTED = {
    "properties": {
        "Attachments": {
            "properties": {
                "attachment_options": {
                    "properties": {
                        "file_types": {
                            "anyOf": [
                                {"type": "null"},
                                {"type": "array", "maxItems": 0},
                                {"type": "array", "contains": {"const": "image"}},
                            ]
                        }
                    }
                }
            }
        }
    }
}


def add_root_rules(form: dict) -> dict:
    if "if" in form:  # already applied
        return form
    form["if"] = PHOTOS_SELECTED
    form["then"] = {"properties": {ANNEX: form["properties"].pop(ANNEX)}}
    return form


if __name__ == "__main__":
    path = sys.argv[1]
    with open(path) as f:
        form = json.load(f)
    with open(path, "w") as f:
        json.dump(add_root_rules(form), f, indent=2, ensure_ascii=False)
        f.write("\n")
