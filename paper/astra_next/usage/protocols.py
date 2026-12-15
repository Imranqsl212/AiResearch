"""Independent transcription of the study's public limits. No planner imports."""
from dataclasses import dataclass


SEED = 20261215
OLLAMA = "0.35.0"
PROFILES = {
    "q": ("qwen2.5-coder:1.5b", "d7372fd828518a4d38b1eb196c673c31a85f2ed302b3d1e406c4c2d1b64a0668"),
    "g": ("granite4:micro", "89962fcc75239ac434cdebceb6b7e0669397f92eaef9c487774b718bc36a3e5f"),
    "t": ("qwen3:4b-instruct-2507-q4_K_M", "0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0"),
}


@dataclass(frozen=True)
class Study:
    design: str
    profiles: str
    context: int
    # Each tuple gives the schema field (or plain text), output limit and assignment count.
    settings: tuple
    closes: str | None = None
    opens: str | None = None
    first_before: str | None = None


STUDIES = {
    "cal": Study("CALIBRATION.md", "qg", 2048,
                 (("answer", 32, 16), ("file", 384, 16), ("text", 384, 16))),
    "screen": Study("SCREEN.md", "qgt", 2048,
                    (("answer", 32, 16), ("file", 384, 32), ("text", 384, 32))),
    "panel": Study("PANEL.md", "qgt", 2048, (("answer", 32, 3680),), "2026-12-15T20:00:00+00:00"),
    "transfer": Study("transfer/README.md", "tg", 4096, (("answer", 32, 1440), ("text", 1152, 720)),
                      "2026-12-16T04:15:00+00:00"),
    "clarify": Study("clarify/README.md", "tg", 4096, (("answer", 32, 1000), ("text", 1152, 40)),
                     "2026-12-16T06:30:00+00:00"),
    "authority": Study("authority-v1", "tg", 4096, (("answer", 32, 304),), "2026-12-16T07:15:00+00:00"),
    "forecast": Study("forecast/README.md", "tg", 4096, (("answer", 32, 400),), "2026-12-16T07:40:00+00:00"),
    "priors": Study("priors-v1", "tg", 2048, (("answer", 32, 480),), "2026-12-16T08:00:00+00:00"),
    "cycle": Study("balanced_history/PROTOCOL.md", "qgt", 2048, (("answer", 32, 768),),
                   "2026-12-16T08:15:00+00:00", "2026-12-15T18:00:00+00:00"),
    "js_transfer": Study("js_transfer/README.md", "tg", 2048, (("answer", 32, 280), ("text", 512, 280)),
                         "2026-12-16T08:35:00+00:00"),
    "crossed": Study("crossed/PROTOCOL.md", "tg", 2048, (("answer", 32, 3584),),
                     "2026-12-16T08:40:00+00:00"),
    "modules": Study("module_scope/README.md", "tg", 4096, (("answer", 48, 22), ("text", 1152, 84)),
                     "2026-12-16T07:00:00+00:00", first_before="2026-12-16T05:15:00+00:00"),
}
EXPECTED = {f"{name}_{p}": (study, p) for name, study in STUDIES.items() for p in study.profiles}
DOCUMENTS = {s.design: s.design for s in STUDIES.values()}
DOCUMENTS.update({"authority-v1": "authority/PROTOCOL.md", "priors-v1": "priors/PROTOCOL.md"})
