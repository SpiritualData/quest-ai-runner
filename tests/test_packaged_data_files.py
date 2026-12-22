"""Every JSON and YAML data file of the package is named in ``[tool.setuptools.package-data]``: an installed wheel holds only those. On 22 Dec 2026 production
logged a FileNotFoundError for ``path_examples.jsonl``, which every editable checkout had and no installed copy did."""
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "quest_ai_runner"


def test_every_json_and_yaml_data_file_is_shipped():
    patterns = tomllib.loads((ROOT / "pyproject.toml").read_text())["tool"]["setuptools"]["package-data"]["quest_ai_runner"]
    shipped = {path for pattern in patterns for path in PACKAGE.glob(pattern)}
    wanted = [path for suffix in ("*.json", "*.jsonl", "*.yaml", "*.yml") for path in PACKAGE.rglob(suffix)
              if not {"tests", "evaluation", "fixtures", "cases", "__pycache__"} & set(path.relative_to(PACKAGE).parts)]
    assert not sorted(str(path.relative_to(PACKAGE)) for path in wanted if path not in shipped)
