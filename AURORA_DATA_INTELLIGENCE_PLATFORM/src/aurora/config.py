from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[2]

def load_config(path=None):
    """Load YAML configuration and return a dictionary."""
    config_path = Path(path) if path else ROOT / "config" / "settings.yaml"
    with config_path.open("r", encoding="utf-8") as file:
        return yaml.safe_load(file)

def resolve_path(value):
    """Resolve relative paths from the project root."""
    path = Path(value)
    return path if path.is_absolute() else ROOT / path
