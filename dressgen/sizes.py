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

    # ---- derived (inferred) measurements; a measured value in `extra` replaces the estimate ----
    @property
    def neck(self) -> float:
        # Child neck circumference is roughly 0.37 x chest + 5 cm (inferred; ~27 cm at 110 cm).
        return float(self.extra.get("neck") or round(0.37 * self.chest + 5.0, 1))

    @property
    def upper_arm(self) -> float:
        # Upper-arm girth ~0.30 x chest (inferred; ~18 cm at 110 cm).
        return float(self.extra.get("upper_arm") or round(0.30 * self.chest, 1))

    @property
    def wrist(self) -> float:
        return float(self.extra.get("wrist") or round(0.21 * self.chest, 1))

    @property
    def head(self) -> float:
        # Head circumference grows slowly; ~51 cm at 110 cm, ~54 cm at 152 cm (recalled growth-chart values).
        return float(self.extra.get("head") or round(51.0 + (self.height - 110.0) * 0.07, 1))

    def measured(self, name) -> bool:
        """True when `name` was measured (given in `extra`), False when it is an estimate."""
        return bool(self.extra.get(name))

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


# ------------------------------------------------------------------ custom measurements
# Measurements a seamstress takes on the child (cm). Required ones first.
MEASUREMENTS = [
    # key, label, required, how to measure
    ("height", "Height", True, "Barefoot, against a wall."),
    ("chest", "Chest", True, "Fullest part, under the arms, tape level, over a vest."),
    ("waist", "Waist", True, "Natural waist (where she bends sideways); tape snug, not tight."),
    ("hip", "Hip", True, "Fullest part of the seat."),
    ("back_waist", "Back waist length", True, "From the bone at the base of the neck (C7) down the spine to the waist."),
    ("arm", "Arm length", True, "Shoulder point to wrist bone, arm slightly bent."),
    ("shoulder", "Shoulder length", True, "Side of the neck to the shoulder point."),
    ("outside_leg", "Waist to floor", True, "At the side, from the waist to the floor, barefoot."),
    ("neck", "Neck", False, "Round the base of the neck."),
    ("upper_arm", "Upper arm", False, "Fullest part of the upper arm, arm relaxed."),
    ("wrist", "Wrist", False, "Round the wrist bone."),
    ("head", "Head", False, "Round the head above the ears and eyebrows (for the huipil neck)."),
    ("skirt_length", "Skirt length", False, "Finished skirt, waist to hem. Leave blank for mid-calf (0.68 x waist to floor)."),
]

# Plausible ranges (cm) for children 92-170 cm tall; outside them the pattern still drafts,
# but the result is flagged (inferred limits, set wide on purpose).
RANGES = {"height": (90, 175), "chest": (48, 95), "waist": (44, 85), "hip": (50, 100), "back_waist": (20, 44),
          "arm": (28, 62), "shoulder": (6, 14), "outside_leg": (50, 110), "neck": (22, 36), "upper_arm": (14, 30),
          "wrist": (10, 18), "head": (46, 58), "skirt_length": (20, 90)}


def custom_size(code="custom", label="custom", **m) -> Size:
    """Size from measured values (cm). Optional keys: neck, upper_arm, wrist, head, skirt_length."""
    missing = [k for k, _, req, _ in MEASUREMENTS if req and not m.get(k)]
    if missing:
        raise ValueError("missing measurements: " + ", ".join(missing))
    extra = {k: float(m[k]) for k in ("neck", "upper_arm", "wrist", "head", "skirt_length") if m.get(k)}
    return Size(code, label, float(m["height"]), float(m["chest"]), float(m["waist"]), float(m["hip"]),
                float(m["back_waist"]), float(m["arm"]), float(m["outside_leg"]), float(m["shoulder"]), extra)


def check(sz: Size):
    """Plausibility warnings for a set of measurements (list of strings)."""
    w = []
    d = sz.as_dict()
    d.update(sz.extra)
    for k, (lo, hi) in RANGES.items():
        v = d.get(k)
        if v and not (lo <= float(v) <= hi):
            w.append(f"{k} = {v} cm is outside {lo}-{hi} cm: check the measurement.")
    if sz.waist > sz.chest + 2:
        w.append("Waist is larger than chest: check both. The bodice blocks assume waist <= chest.")
    if sz.hip < sz.waist:
        w.append("Hip is smaller than waist: check both.")
    ref = 26.5 / 110.0
    if abs(sz.back_waist / sz.height - ref) > 0.06:
        w.append("Back waist length is unusual for this height: measure again from C7 to the waist.")
    for k in ("neck", "upper_arm", "wrist", "head"):
        if not sz.measured(k):
            w.append(f"{k} is estimated from the {'height' if k == 'head' else 'chest'} ({getattr(sz, k):.1f} cm): measure it for a better fit.")
    return w
