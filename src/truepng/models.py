from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class CheckerSpec:
    cell: int
    origin_x: int
    origin_y: int
    color0: tuple[int, int, int]
    color1: tuple[int, int, int]
    confidence: float
    tolerance: float


@dataclass
class ImageReport:
    success: bool
    input_path: str
    output_path: str | None
    mime_type: str | None
    method: str
    checker_detected: bool
    checker_confidence: float
    model: str | None
    width: int
    height: int
    alpha_min: int
    alpha_max: int
    transparent_pixels: int
    semi_transparent_pixels: int
    processing_time_ms: int
    warnings: list[str] = field(default_factory=list)
    checker_residue_score: float = 0.0

    def payload(self) -> dict:
        data = asdict(self)
        if self.output_path:
            data["file_uri"] = Path(self.output_path).as_uri()
        return data
