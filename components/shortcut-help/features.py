"""Validated optional features for the dotfiles installer."""

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class Selection:
    hyprland_guide: bool = False

    @classmethod
    def read(cls, path: Path) -> "Selection":
        if not path.exists():
            return cls()
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or set(data) - {"schema_version", "features"}:
            raise ValueError("Feature file must contain schema_version and features")
        if type(data.get("schema_version")) is not int or data["schema_version"] != 1:
            raise ValueError("Unsupported feature schema_version; expected 1")
        features = data.get("features", {})
        if not isinstance(features, dict) or set(features) - {"shortcut_guide"}:
            raise ValueError("Unknown optional feature; expected shortcut_guide")
        if (
            "shortcut_guide" in features
            and type(features["shortcut_guide"]) is not bool
        ):
            raise ValueError("features.shortcut_guide must be true or false")
        return cls(features.get("shortcut_guide", False))

    def document(self) -> dict[str, object]:
        return {
            "schema_version": 1,
            "features": {"shortcut_guide": self.hyprland_guide},
        }

    def encoded(self) -> bytes:
        return (json.dumps(self.document(), indent=2) + "\n").encode()
