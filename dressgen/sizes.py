"""Body measurements for the three graded sizes (all values in cm).

Source (verified, read 2026-12-29): Ottobre design size charts
- pre-schoolers chart, heights 92-122 cm: https://www.ottobredesign.com/wp/wp-content/uploads/fill-in_size-chart_pre-schoolers_EN.pdf
- girls chart, heights 128-170 cm: https://www.ottobredesign.com/pages/girls-128-170cm

Columns taken directly from the charts: height, chest, waist, hip, back waist length,
arm length, outside leg length, shoulder length.
Derived columns (inferred, not in the charts, check on the child): neck, upper arm,
head circumference, wrist. Formulas are in `derived()`.

US "T" labels are approximate retail labels. Base size for fit is 110 cm (Gaia).
"""
from dataclasses import dataclass, field, asdict


@dataclass(frozen=True)
class Size:
    code: str          # label used in file names
    us_label: str      # retail label given in the brief
    height: float
    chest: float
    waist: float
    hip: float
    back_waist: float  # nape (C7) to natural waist, along the back
    arm: float         # shoulder point to wrist
    outside_leg: float # waist to floor at the side
    shoulder: float    # neck point to shoulder point
    extra: dict = field(default_factory=dict)

    # ---- derived (inferred) measurements ----
    @property
    def neck(self) -> float:
        # Child neck circumference is roughly 0.37 x chest + 5 cm (inferred; ~27 cm at 110 cm).
        return round(0.37 * self.chest + 5.0, 1)

    @property
    def upper_arm(self) -> float:
        # Upper-arm girth ~0.30 x chest (inferred; ~18 cm at 110 cm).
        return round(0.30 * self.chest, 1)

    @property
    def wrist(self) -> float:
        return round(0.21 * self.chest, 1)

    @property
    def head(self) -> float:
        # Head circumference grows slowly; ~51 cm at 110 cm, ~54 cm at 152 cm (recalled growth-chart values).
        return round(51.0 + (self.height - 110.0) * 0.07, 1)

    def as_dict(self):
        d = asdict(self)
        d.update(neck=self.neck, upper_arm=self.upper_arm, wrist=self.wrist, head=self.head)
        return d


SIZES = {
    "110": Size("110", "5T (4T-5T)", 110, 60, 56, 64, 26.5, 38, 66, 9.2),
    "122": Size("122", "7T", 122, 64, 58, 68, 29.5, 42, 74, 10.0),
    "152": Size("152", "12 (girls)", 152, 76, 66, 82, 37.0, 52, 93.5, 12.0),
}

BASE = "110"
ORDER = ["110", "122", "152"]
