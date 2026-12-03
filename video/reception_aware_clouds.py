"""Manim CE script for the 180-second (3-minute) educational thesis walkthrough:
"Pre-Inference Abstention: Reception-Aware Selective Cloud Detection in Meteor LRPT Imagery"

Render (1920x1080, 30 FPS):
    manim -qh --fps 30 reception_aware_clouds.py ReceptionAwareCloudsVideo
"""

from __future__ import annotations

import os
import random
from pathlib import Path
from typing import Sequence

import numpy as np
from manim import *

# ---------------------------------------------------------------------------
# Deterministic configuration & paths
# ---------------------------------------------------------------------------
SEED = 42
random.seed(SEED)
np.random.seed(SEED)

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_IMAGE_PATH = BASE_DIR / "assets" / "orbit_mcir_panel.png"
SAT_IMAGE_PATH = Path(os.environ.get("THESIS_SAT_IMAGE", str(DEFAULT_IMAGE_PATH)))
AUDIO_DIR = BASE_DIR / "audio"

SCENE_DURATION = 18.0
TOTAL_SCENES = 10

# ---------------------------------------------------------------------------
# Academic dark-navy color palette (paired with labels/textures)
# ---------------------------------------------------------------------------
BG_NAVY = "#0B132B"
PANEL_BG = "#14213D"
PANEL_BORDER = "#334155"
TEXT_WHITE = "#F8FAFC"
TEXT_MUTED = "#94A3B8"
ACCENT_CYAN = "#38BDF8"

COLOR_CLOUD = "#67E8F9"      # Light cyan
COLOR_CLEAR = "#3B826E"      # Muted green
COLOR_UNKNOWN = "#F59E0B"    # Amber (always paired with hatching)
COLOR_ERROR = "#FB7185"      # Coral red

FONT_SANS = "Helvetica Neue"


# ---------------------------------------------------------------------------
# Reusable timing & UI helpers
# ---------------------------------------------------------------------------
class SceneTimer:
    """Tracks elapsed time within each 18-second scene so total = 180.0s."""

    def __init__(self, scene: Scene, scene_index: int, duration: float = SCENE_DURATION):
        self.scene = scene
        self.scene_index = scene_index
        self.duration = duration
        self.elapsed = 0.0

    def play(self, *anims, run_time: float = 1.0, **kwargs) -> None:
        self.scene.play(*anims, run_time=run_time, **kwargs)
        self.elapsed += run_time

    def wait(self, run_time: float) -> None:
        if run_time > 1e-4:
            self.scene.wait(run_time)
            self.elapsed += run_time

    def finish(self) -> None:
        remaining = self.duration - self.elapsed
        if remaining > 1e-4:
            self.scene.wait(remaining)
            self.elapsed += remaining


def make_badge(text: str, color: str = ACCENT_CYAN, bg: str = PANEL_BG) -> VGroup:
    """Create a compact pill badge for scene headers or disclaimers."""
    label = Text(text, font=FONT_SANS, font_size=15, color=color, weight=BOLD)
    box = RoundedRectangle(
        corner_radius=0.1,
        width=label.width + 0.34,
        height=label.height + 0.18,
        fill_color=bg,
        fill_opacity=0.92,
        stroke_color=color,
        stroke_width=1.3,
    )
    label.move_to(box.get_center())
    return VGroup(box, label)


def make_header(title_str: str, demo_badge: bool = False) -> VGroup:
    """Create a top header inside safe margins, with optional demo badge."""
    title = Text(title_str, font=FONT_SANS, font_size=26, color=TEXT_WHITE, weight=BOLD)
    title.to_edge(UP, buff=0.28).to_edge(LEFT, buff=0.55)
    group = VGroup(title)
    if demo_badge:
        badge = make_badge("Proposed workflow · Illustrative example", color=ACCENT_CYAN)
        badge.to_edge(UP, buff=0.28).to_edge(RIGHT, buff=0.55)
        group.add(badge)
    return group


def make_subtitle(line1: str, line2: str = "") -> VGroup:
    """Create a readable 1- or 2-line bottom subtitle inside safe margins."""
    content = f"{line1}\n{line2}".strip() if line2 else line1
    txt = Text(
        content,
        font=FONT_SANS,
        font_size=20,
        color=TEXT_WHITE,
        line_spacing=1.15,
    )
    if txt.width > 12.2:
        txt.scale_to_fit_width(12.2)
    bg = RoundedRectangle(
        corner_radius=0.12,
        width=txt.width + 0.5,
        height=txt.height + 0.24,
        fill_color="#050914",
        fill_opacity=0.86,
        stroke_color=PANEL_BORDER,
        stroke_width=1.0,
    )
    grp = VGroup(bg, txt)
    txt.move_to(bg.get_center())
    grp.to_edge(DOWN, buff=0.22)
    return grp


def make_pipeline_node(
    title: str,
    subtitle: str = "",
    width: float = 2.0,
    height: float = 0.95,
    accent: str = ACCENT_CYAN,
) -> VGroup:
    """Create a clean pipeline box with title and optional role subtitle."""
    box = RoundedRectangle(
        corner_radius=0.12,
        width=width,
        height=height,
        fill_color=PANEL_BG,
        fill_opacity=0.95,
        stroke_color=accent,
        stroke_width=1.8,
    )
    t = Text(title, font=FONT_SANS, font_size=17, color=TEXT_WHITE, weight=BOLD)
    if subtitle:
        s = Text(subtitle, font=FONT_SANS, font_size=13, color=TEXT_MUTED)
        lbl = VGroup(t, s).arrange(DOWN, buff=0.06)
    else:
        lbl = t
    if lbl.width > width - 0.18:
        lbl.scale_to_fit_width(width - 0.18)
    lbl.move_to(box.get_center())
    return VGroup(box, lbl)


def make_hatched_cell(size: float, color: str = COLOR_UNKNOWN) -> VGroup:
    """Create a square cell with diagonal hatching for unknown/rejected states."""
    sq = Square(
        side_length=size,
        fill_color=color,
        fill_opacity=0.28,
        stroke_color=BG_NAVY,
        stroke_width=1.2,
    )
    d = size * 0.44
    line1 = Line([-d, 0, 0], [0, d, 0], color=color, stroke_width=1.6)
    line2 = Line([-d, -d, 0], [d, d, 0], color=color, stroke_width=1.6)
    line3 = Line([0, -d, 0], [d, 0, 0], color=color, stroke_width=1.6)
    hatch = VGroup(line1, line2, line3).move_to(sq.get_center())
    return VGroup(sq, hatch)


def make_class_grid(
    rows: int = 10,
    cols: int = 10,
    cell_size: float = 0.34,
    n_cloud: int = 40,
    n_clear: int = 40,
    n_unknown: int = 20,
) -> tuple[VGroup, list[VGroup], list[str]]:
    """Build a deterministic grid with labeled/textured classes."""
    assert n_cloud + n_clear + n_unknown == rows * cols
    grid_types: list[str] = ["cloud"] * n_cloud + ["unknown"] * n_unknown + ["clear"] * n_clear

    cells: list[VGroup] = []
    for idx, kind in enumerate(grid_types):
        r, c = divmod(idx, cols)
        if kind == "cloud":
            cell = VGroup(
                Square(
                    side_length=cell_size,
                    fill_color=COLOR_CLOUD,
                    fill_opacity=0.88,
                    stroke_color=BG_NAVY,
                    stroke_width=1.2,
                )
            )
        elif kind == "clear":
            cell = VGroup(
                Square(
                    side_length=cell_size,
                    fill_color=COLOR_CLEAR,
                    fill_opacity=0.88,
                    stroke_color=BG_NAVY,
                    stroke_width=1.2,
                )
            )
        else:
            cell = make_hatched_cell(cell_size, COLOR_UNKNOWN)
        cell.move_to([(c - (cols - 1) / 2) * cell_size, ((rows - 1) / 2 - r) * cell_size, 0])
        cells.append(cell)

    return VGroup(*cells), cells, grid_types


def make_legend(items: Sequence[tuple[str, str, bool]]) -> VGroup:
    """Create a vertical legend pairing color with label & texture."""
    rows = []
    for label, color, hatched in items:
        swatch = (
            make_hatched_cell(0.24, color)
            if hatched
            else Square(
                side_length=0.24,
                fill_color=color,
                fill_opacity=0.9,
                stroke_color=TEXT_WHITE,
                stroke_width=0.8,
            )
        )
        txt = Text(label, font=FONT_SANS, font_size=16, color=TEXT_WHITE)
        row = VGroup(swatch, txt).arrange(RIGHT, buff=0.14)
        rows.append(row)
    return VGroup(*rows).arrange(DOWN, aligned_edge=LEFT, buff=0.14)


# ---------------------------------------------------------------------------
# Main 180-second (3-minute) Educational Video Scene
# ---------------------------------------------------------------------------
class ReceptionAwareCloudsVideo(MovingCameraScene):
    def construct(self) -> None:
        self.camera.background_color = BG_NAVY
        self.play_scene_01()
        self.play_scene_02()
        self.play_scene_03()
        self.play_scene_04()
        self.play_scene_05()
        self.play_scene_06()
        self.play_scene_07()
        self.play_scene_08()
        self.play_scene_09()
        self.play_scene_10()

    def _start_audio(self, scene_idx: int) -> None:
        wav_path = AUDIO_DIR / f"scene_{scene_idx:02d}.wav"
        if wav_path.exists():
            self.add_sound(str(wav_path))

    def _clear_scene(self, timer: SceneTimer) -> None:
        if self.mobjects:
            timer.play(FadeOut(*self.mobjects), run_time=0.5)

    # -----------------------------------------------------------------------
    # Scene 1 (00:00-00:18): A real satellite image
    # -----------------------------------------------------------------------
    def play_scene_01(self) -> None:
        t = SceneTimer(self, 1)
        self._start_audio(1)

        sat_img = ImageMobject(str(SAT_IMAGE_PATH))
        sat_img.height = 5.15
        sat_img.move_to([-2.9, 0.25, 0])
        img_frame = SurroundingRectangle(sat_img, color=PANEL_BORDER, buff=0.04, stroke_width=1.5)
        real_tag = make_badge("Real pass · Meteor M2-4", color=TEXT_WHITE)
        real_tag.next_to(sat_img, UP, buff=0.12).align_to(sat_img, LEFT)

        title = Text(
            "Pre-Inference Abstention\nin Satellite Cloud Detection",
            font=FONT_SANS,
            font_size=30,
            color=TEXT_WHITE,
            weight=BOLD,
            line_spacing=1.15,
        )
        question = Text(
            "How do we detect clouds without guessing on broken data?",
            font=FONT_SANS,
            font_size=19,
            color=ACCENT_CYAN,
        )
        meta_lines = VGroup(
            Text("Satellite: Meteor M2-4 (LRPT)", font=FONT_SANS, font_size=17, color=TEXT_WHITE),
            Text("Time: Nov 21, 2026 · 03:00 AM PHT", font=FONT_SANS, font_size=17, color=TEXT_WHITE),
            Text("Peak elevation: 66.9°", font=FONT_SANS, font_size=17, color=TEXT_WHITE),
            Text("Partial IR composite · Philippines & nearby", font=FONT_SANS, font_size=15, color=TEXT_MUTED),
            Text("Orbital estimate · Landmark alignment unvalidated", font=FONT_SANS, font_size=14, color=COLOR_UNKNOWN),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        meta_box = RoundedRectangle(
            corner_radius=0.12,
            width=meta_lines.width + 0.45,
            height=meta_lines.height + 0.36,
            fill_color=PANEL_BG,
            fill_opacity=0.92,
            stroke_color=PANEL_BORDER,
            stroke_width=1.2,
        )
        meta_lines.move_to(meta_box.get_center())
        meta_card = VGroup(meta_box, meta_lines)

        right_col = VGroup(title, question, meta_card).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        right_col.move_to([2.65, 0.3, 0])

        sub = make_subtitle(
            "Here is a real weather satellite image from Meteor M2-4 over the Philippines.",
            "How do we detect clouds without guessing on broken data?",
        )

        cloud_ribbon = Polygon(
            sat_img.get_corner(UL) + [1.0, -1.75, 0],
            sat_img.get_corner(UR) + [-0.25, -0.75, 0],
            sat_img.get_corner(UR) + [-0.45, -1.55, 0],
            sat_img.get_corner(UL) + [0.85, -2.25, 0],
            color=COLOR_CLOUD,
            stroke_width=2.5,
        )
        cloud_lbl = Text("Bright clouds", font=FONT_SANS, font_size=15, color=COLOR_CLOUD, weight=BOLD)
        cloud_lbl.next_to(cloud_ribbon, UP, buff=0.06)

        gap_strip = Rectangle(
            width=sat_img.width * 0.96,
            height=0.24,
            color=COLOR_UNKNOWN,
            stroke_width=2.5,
        ).move_to(sat_img.get_center() + [0.0, 0.36, 0])
        gap_lbl = Text("Missing radio-signal stripe", font=FONT_SANS, font_size=15, color=COLOR_UNKNOWN, weight=BOLD)
        gap_lbl.next_to(gap_strip, DOWN, buff=0.08)

        t.play(
            FadeIn(sat_img, img_frame, real_tag),
            Write(title),
            FadeIn(question, meta_card, sub),
            run_time=2.0,
        )
        t.wait(3.2)
        t.play(Create(cloud_ribbon), FadeIn(cloud_lbl), run_time=1.4)
        t.wait(2.2)
        t.play(Create(gap_strip), FadeIn(gap_lbl), run_time=1.4)
        t.finish()
        self._clear_scene(t)

    # -----------------------------------------------------------------------
    # Scene 2 (00:18-00:36): How the image reaches us (scanlines!)
    # -----------------------------------------------------------------------
    def play_scene_02(self) -> None:
        t = SceneTimer(self, 2)
        self._start_audio(2)

        header = make_header("How the Image Reaches Us")
        sub = make_subtitle(
            "Our antenna and SDR catch the signal, a Raspberry Pi records it, and the computer",
            "decodes it line by line. When the signal cuts out, horizontal scanlines go missing.",
        )

        nodes = [
            make_pipeline_node("Satellite", "Meteor M2-4", width=1.85),
            make_pipeline_node("Antenna + SDR", "Software-defined radio", width=2.25),
            make_pipeline_node("Raspberry Pi", "Records raw signal", width=2.05, accent=COLOR_CLEAR),
            make_pipeline_node("Computer + SatDump", "Decodes line by line", width=2.35, accent=COLOR_CLEAR),
        ]
        pipe_row = VGroup(*nodes).arrange(RIGHT, buff=0.45).move_to([0, 1.7, 0])
        arrows = VGroup(*[
            Arrow(nodes[i].get_right(), nodes[i + 1].get_left(), buff=0.08, color=TEXT_MUTED, stroke_width=2.2)
            for i in range(3)
        ])

        # Visual scanline-by-scanline buildup below
        scan_title = Text("Decoded image built row by row (scanlines):", font=FONT_SANS, font_size=17, color=TEXT_WHITE, weight=BOLD)
        scan_rows = VGroup()
        row_colors = [COLOR_CLOUD, COLOR_CLOUD, COLOR_CLEAR, COLOR_UNKNOWN, COLOR_UNKNOWN, COLOR_CLEAR, COLOR_CLOUD, COLOR_CLEAR]
        for idx, col in enumerate(row_colors):
            if col == COLOR_UNKNOWN:
                r_box = Rectangle(width=5.2, height=0.22, fill_color="#050914", fill_opacity=0.95, stroke_color=COLOR_UNKNOWN, stroke_width=1.4)
                r_txt = Text("Signal lost → missing scanline", font=FONT_SANS, font_size=12, color=COLOR_UNKNOWN, weight=BOLD).move_to(r_box.get_center())
                scan_rows.add(VGroup(r_box, r_txt))
            else:
                r_box = Rectangle(width=5.2, height=0.22, fill_color=col, fill_opacity=0.75, stroke_color=BG_NAVY, stroke_width=1.0)
                scan_rows.add(r_box)
        scan_rows.arrange(DOWN, buff=0.04)
        scan_grp = VGroup(scan_title, scan_rows).arrange(DOWN, buff=0.18).move_to([0, -0.7, 0])

        loss_badge = make_badge("Illustration of scanline loss", color=COLOR_UNKNOWN).next_to(scan_grp, DOWN, buff=0.18)

        t.play(FadeIn(header, sub), FadeIn(pipe_row, arrows, lag_ratio=0.12), run_time=2.2)
        t.play(FadeIn(scan_title, loss_badge), run_time=1.0)
        for row in scan_rows:
            t.play(FadeIn(row, shift=RIGHT * 0.2), run_time=0.7)
        t.finish()
        self._clear_scene(t)

    # -----------------------------------------------------------------------
    # Scene 3 (00:36-00:54): Why dark gaps fool computers
    # -----------------------------------------------------------------------
    def play_scene_03(self) -> None:
        t = SceneTimer(self, 3)
        self._start_audio(3)

        header = make_header("Why Dark Gaps Fool Computers")
        sub = make_subtitle(
            "Dark ocean is real data, and a black gap is missing data—yet both look dark.",
            "Treating a missing stripe as clear sky underestimates cloud cover.",
        )

        sat_img = ImageMobject(str(SAT_IMAGE_PATH))
        sat_img.height = 4.6
        sat_img.move_to([-3.6, 0.2, 0])

        gap_box = Rectangle(width=sat_img.width * 0.85, height=0.35, color=COLOR_UNKNOWN, stroke_width=2.5)
        gap_box.move_to(sat_img.get_center() + [0.0, 0.35, 0])

        ocean_box = Rectangle(width=1.4, height=0.65, color=COLOR_CLEAR, stroke_width=2.5)
        ocean_box.move_to(sat_img.get_center() + [-0.5, -0.35, 0])

        card_gap = make_pipeline_node("Black Gap", "Missing data (no signal)", width=3.2, height=0.85, accent=COLOR_UNKNOWN)
        card_ocean = make_pipeline_node("Dark Ocean", "Valid clear-sky observation", width=3.2, height=0.85, accent=COLOR_CLEAR)
        vs_txt = Text("Both look dark!", font=FONT_SANS, font_size=18, color=TEXT_WHITE, weight=BOLD)
        cards = VGroup(card_gap, vs_txt, card_ocean).arrange(DOWN, buff=0.22).move_to([2.5, 1.1, 0])

        # Crossed-out wrong assumption
        unk_pill = make_badge("Missing stripe", color=COLOR_UNKNOWN)
        clr_pill = make_badge("Clear sky", color=COLOR_CLEAR)
        pair = VGroup(unk_pill, clr_pill).arrange(RIGHT, buff=1.1).move_to([2.5, -0.95, 0])
        bad_arrow = Arrow(unk_pill.get_right(), clr_pill.get_left(), buff=0.08, color=COLOR_ERROR, stroke_width=3.5)
        cross = VGroup(
            Line([-0.2, -0.2, 0], [0.2, 0.2, 0], color=COLOR_ERROR, stroke_width=5),
            Line([-0.2, 0.2, 0], [0.2, -0.2, 0], color=COLOR_ERROR, stroke_width=5),
        ).move_to(bad_arrow.get_center())
        err_txt = Text("Underestimates cloud cover!", font=FONT_SANS, font_size=16, color=COLOR_ERROR, weight=BOLD).next_to(pair, DOWN, buff=0.14)
        thin_note = Text("Also: not every thin horizontal line is a gap.", font=FONT_SANS, font_size=15, color=TEXT_MUTED).next_to(err_txt, DOWN, buff=0.18)

        t.play(FadeIn(header, sub, sat_img), run_time=1.8)
        t.play(Create(gap_box), Create(ocean_box), FadeIn(cards), run_time=2.2)
        t.wait(2.5)
        t.play(FadeIn(pair), GrowArrow(bad_arrow), run_time=1.5)
        t.play(Create(cross), FadeIn(err_txt, thin_note), run_time=1.5)
        t.finish()
        self._clear_scene(t)

    # -----------------------------------------------------------------------
    # Scene 4 (00:54-01:12): Why standard ML wastes compute & gets fooled
    # -----------------------------------------------------------------------
    def play_scene_04(self) -> None:
        t = SceneTimer(self, 4)
        self._start_audio(4)

        header = make_header("Why Standard ML Fails Here", demo_badge=True)
        sub = make_subtitle(
            "Standard ML runs on every pixel and forces a guess. A broken scanline can look",
            "like dark ocean—fooling the model into being confident and wrong while wasting CPU.",
        )

        bad_input = make_pipeline_node("Broken Scanline", "Pixels = 0 (looks dark)", width=2.8, height=0.95, accent=COLOR_UNKNOWN)
        ml_box = make_pipeline_node("Standard ML Model", "Runs on EVERY pixel", width=3.1, height=1.1, accent=TEXT_MUTED)
        wrong_out = make_pipeline_node("Clear (95% sure!)", "Confident AND wrong", width=2.9, height=0.95, accent=COLOR_ERROR)

        flow = VGroup(bad_input, ml_box, wrong_out).arrange(RIGHT, buff=0.9).move_to([0, 0.85, 0])
        a1 = Arrow(bad_input.get_right(), ml_box.get_left(), buff=0.08, color=TEXT_MUTED)
        a2 = Arrow(ml_box.get_right(), wrong_out.get_left(), buff=0.08, color=COLOR_ERROR)

        # Two problems callout
        prob1 = make_badge("Problem 1: Confidence scores can be fooled by dark gaps", color=COLOR_ERROR)
        prob2 = make_badge("Problem 2: Wastes CPU time predicting on garbage pixels", color=COLOR_UNKNOWN)
        probs = VGroup(prob1, prob2).arrange(DOWN, buff=0.25).move_to([0, -1.15, 0])

        t.play(FadeIn(header, sub, bad_input), run_time=1.8)
        t.play(GrowArrow(a1), FadeIn(ml_box), run_time=1.6)
        t.play(GrowArrow(a2), FadeIn(wrong_out), run_time=1.8)
        t.wait(2.5)
        t.play(FadeIn(prob1), run_time=1.4)
        t.play(FadeIn(prob2), run_time=1.4)
        t.finish()
        self._clear_scene(t)

    # -----------------------------------------------------------------------
    # Scene 5 (01:12-01:30): Our CS Idea: Gate Before You Predict
    # -----------------------------------------------------------------------
    def play_scene_05(self) -> None:
        t = SceneTimer(self, 5)
        self._start_audio(5)

        header = make_header("Our CS Idea: Gate Before You Predict", demo_badge=True)
        sub = make_subtitle(
            "Before the cloud model even runs, a fast gate inspects each scanline.",
            "Like a bouncer at a door—if the data is broken, it never enters the model.",
        )

        in_clean = make_pipeline_node("Clean Scanline", "Valid radio data", width=2.4, height=0.82, accent=COLOR_CLEAR)
        in_broken = make_pipeline_node("Broken Scanline", "Lost radio sync", width=2.4, height=0.82, accent=COLOR_UNKNOWN)
        inputs = VGroup(in_clean, in_broken).arrange(DOWN, buff=0.8).move_to([-4.5, 0.35, 0])

        gate = make_pipeline_node("Pre-Inference Gate", "Fast O(N) check", width=2.7, height=2.2, accent=ACCENT_CYAN).move_to([-0.8, 0.35, 0])

        model = make_pipeline_node("Cloud Model", "Runs ONLY on clean data", width=2.8, height=0.9, accent=COLOR_CLOUD).move_to([3.7, 1.15, 0])
        skip_box = make_pipeline_node("Marked: Unknown", "Skipped! (0 ML compute)", width=2.8, height=0.9, accent=COLOR_UNKNOWN).move_to([3.7, -0.55, 0])

        a_in1 = Arrow(in_clean.get_right(), gate.get_left() + [0, 0.55, 0], buff=0.08, color=COLOR_CLEAR)
        a_in2 = Arrow(in_broken.get_right(), gate.get_left() + [0, -0.55, 0], buff=0.08, color=COLOR_UNKNOWN)
        a_out1 = Arrow(gate.get_right() + [0, 0.55, 0], model.get_left(), buff=0.08, color=COLOR_CLEAR)
        a_out2 = Arrow(gate.get_right() + [0, -0.55, 0], skip_box.get_left(), buff=0.08, color=COLOR_UNKNOWN)

        t.play(FadeIn(header, sub, inputs, gate), run_time=2.0)
        t.play(GrowArrow(a_in1), GrowArrow(a_in2), run_time=1.5)
        t.wait(1.8)
        t.play(GrowArrow(a_out1), FadeIn(model), run_time=1.8)
        t.play(GrowArrow(a_out2), FadeIn(skip_box), run_time=1.8)
        t.finish()
        self._clear_scene(t)

    # -----------------------------------------------------------------------
    # Scene 6 (01:30-01:48): Two Cheap Clues
    # -----------------------------------------------------------------------
    def play_scene_06(self) -> None:
        t = SceneTimer(self, 6)
        self._start_audio(6)

        header = make_header("Inside the Gate: Two Cheap Clues", demo_badge=True)
        sub = make_subtitle(
            "The gate uses SatDump decoder flags when radio sync is lost, plus a fast row check",
            "for flat-lined pixels. Bad rows are marked Unknown and skipped, saving CPU time.",
        )

        clue1 = make_pipeline_node(
            "Clue 1: Decoder Flags",
            "SatDump lost sync / packet errors",
            width=4.6,
            height=1.1,
            accent=ACCENT_CYAN,
        )
        clue2 = make_pipeline_node(
            "Clue 2: Fast Row Anomaly Check",
            "Flat-lined (zero-variance) or glitched row",
            width=4.6,
            height=1.1,
            accent=COLOR_UNKNOWN,
        )
        clues = VGroup(clue1, clue2).arrange(DOWN, buff=0.45).move_to([-2.8, 0.35, 0])

        gate_out = make_pipeline_node(
            "If either clue fires:\nMark Unknown & Skip",
            "Model never runs on these rows",
            width=3.8,
            height=1.3,
            accent=COLOR_UNKNOWN,
        ).move_to([3.1, 0.85, 0])

        arr1 = Arrow(clue1.get_right(), gate_out.get_left() + [0, 0.25, 0], buff=0.12, color=ACCENT_CYAN)
        arr2 = Arrow(clue2.get_right(), gate_out.get_left() + [0, -0.25, 0], buff=0.12, color=COLOR_UNKNOWN)

        # Simple visual CPU bar comparison
        cpu_lbl = Text("CPU time used:", font=FONT_SANS, font_size=16, color=TEXT_WHITE, weight=BOLD)
        bar_full = Rectangle(width=3.6, height=0.28, fill_color=COLOR_ERROR, fill_opacity=0.65, stroke_color=TEXT_WHITE, stroke_width=1)
        bar_full_t = Text("Blind ML (100% pixels)", font=FONT_SANS, font_size=13, color=TEXT_WHITE).move_to(bar_full.get_center())
        bar_skip = Rectangle(width=2.5, height=0.28, fill_color=COLOR_CLEAR, fill_opacity=0.8, stroke_color=TEXT_WHITE, stroke_width=1)
        bar_skip_t = Text("With Gate (skips bad rows)", font=FONT_SANS, font_size=13, color=TEXT_WHITE).move_to(bar_skip.get_center())
        cpu_grp = VGroup(
            cpu_lbl,
            VGroup(bar_full, bar_full_t),
            VGroup(bar_skip, bar_skip_t),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([3.1, -1.05, 0])

        t.play(FadeIn(header, sub, clue1), run_time=2.0)
        t.play(FadeIn(clue2), run_time=1.8)
        t.play(GrowArrow(arr1), GrowArrow(arr2), FadeIn(gate_out), run_time=1.8)
        t.play(FadeIn(cpu_grp), run_time=1.8)
        t.finish()
        self._clear_scene(t)

    # -----------------------------------------------------------------------
    # Scene 7 (01:48-02:06): Lightweight Cloud Classifier
    # -----------------------------------------------------------------------
    def play_scene_07(self) -> None:
        t = SceneTimer(self, 7)
        self._start_audio(7)

        header = make_header("Lightweight Cloud Classifier", demo_badge=True)
        sub = make_subtitle(
            "With broken scanlines skipped, we don't need a giant neural network. A simple",
            "Random Forest or Logistic Regression classifies clean pixels in seconds on a laptop.",
        )

        # 3x3 pixel neighborhood schematic
        patch = VGroup(*[
            Square(side_length=0.45, fill_color=COLOR_CLOUD if i in (0, 1, 3, 4) else COLOR_CLEAR, fill_opacity=0.75, stroke_color=BG_NAVY, stroke_width=1.5)
            for i in range(9)
        ]).arrange_in_grid(rows=3, cols=3, buff=0)
        center_hi = SurroundingRectangle(patch[4], color=TEXT_WHITE, buff=0.02, stroke_width=2.5)
        patch_lbl = Text("Clean pixel + 3×3 neighbors\n(brightness, IR, local texture)", font=FONT_SANS, font_size=14, color=TEXT_MUTED, line_spacing=1.15).next_to(patch, DOWN, buff=0.18)
        patch_grp = VGroup(patch, center_hi, patch_lbl).move_to([-4.1, 0.35, 0])

        model = make_pipeline_node(
            "Lightweight Classifier",
            "Random Forest / Logistic Regression",
            width=3.6,
            height=1.25,
            accent=ACCENT_CYAN,
        ).move_to([0.0, 0.35, 0])

        out_cloud = make_badge("Cloud", color=COLOR_CLOUD)
        out_clear = make_badge("Clear Sky", color=COLOR_CLEAR)
        out_conf = Text("+ confidence score\n(for borderline pixels)", font=FONT_SANS, font_size=14, color=TEXT_MUTED, line_spacing=1.15)
        outs = VGroup(out_cloud, out_clear, out_conf).arrange(DOWN, buff=0.22).move_to([4.0, 0.35, 0])

        a1 = Arrow(patch.get_right(), model.get_left(), buff=0.25, color=TEXT_MUTED)
        a2 = Arrow(model.get_right(), outs.get_left(), buff=0.25, color=TEXT_MUTED)

        laptop_badge = make_badge("Runs in seconds on a normal laptop CPU — no GPU required", color=COLOR_CLEAR)
        laptop_badge.move_to([0, -1.75, 0])

        t.play(FadeIn(header, sub, patch_grp), run_time=2.0)
        t.play(GrowArrow(a1), FadeIn(model), run_time=1.8)
        t.play(GrowArrow(a2), FadeIn(outs), run_time=1.8)
        t.play(FadeIn(laptop_badge), run_time=1.5)
        t.finish()
        self._clear_scene(t)

    # -----------------------------------------------------------------------
    # Scene 8 (02:06-02:24): Calculating observed cloud cover
    # -----------------------------------------------------------------------
    def play_scene_08(self) -> None:
        t = SceneTimer(self, 8)
        self._start_audio(8)

        header = make_header("Reporting Cloud Cover Honestly")
        sub = make_subtitle(
            "In a 100-cell example (40 cloudy, 40 clear, 20 unknown), cloud cover among",
            "the 80 observed cells is 40 / 80 = 50%. That only describes what we actually saw.",
        )

        grid, cells, types = make_class_grid(cell_size=0.35)
        grid.move_to([-3.2, 0.2, 0])
        teach_badge = make_badge("Teaching example — equal-area grid", color=ACCENT_CYAN).next_to(grid, UP, buff=0.18)

        counts_tex = MathTex(r"C = 40,\qquad S = 40,\qquad U = 20", font_size=34, color=TEXT_WHITE)
        eq_step1 = MathTex(r"f_{\mathrm{observed}} = \frac{C}{C + S}", font_size=38, color=TEXT_WHITE)
        eq_step2 = MathTex(r"= \frac{40}{80} = 50\%", font_size=38, color=COLOR_CLOUD)
        eq_grp = VGroup(counts_tex, eq_step1, eq_step2).arrange(DOWN, buff=0.32).move_to([2.6, 0.45, 0])

        note = Text("Describes observed cells only", font=FONT_SANS, font_size=17, color=TEXT_MUTED).next_to(eq_grp, DOWN, buff=0.4)

        t.play(FadeIn(header, sub, grid, teach_badge), Write(counts_tex), run_time=2.0)

        dim_anims = [c.animate.set_opacity(0.22) for c, kind in zip(cells, types) if kind == "unknown"]
        obs_rect = SurroundingRectangle(
            VGroup(*[c for c, kind in zip(cells, types) if kind != "unknown"]),
            color=TEXT_WHITE,
            buff=0.06,
            stroke_width=1.8,
        )
        t.play(*dim_anims, Create(obs_rect), Write(eq_step1), run_time=2.2)
        t.play(Write(eq_step2), FadeIn(note), run_time=2.0)
        t.finish()
        self._clear_scene(t)

    # -----------------------------------------------------------------------
    # Scene 9 (02:24-02:42): Showing what remains unknown
    # -----------------------------------------------------------------------
    def play_scene_09(self) -> None:
        t = SceneTimer(self, 9)
        self._start_audio(9)

        header = make_header("Showing What Remains Unknown")
        sub = make_subtitle(
            "If all 20 missing cells were clear, cloud cover would be 40%. If all were cloudy, 60%.",
            "Reporting this 40%–60% range shows both our answer and what remains unknown.",
        )

        grid_l, cells_l, types_l = make_class_grid(cell_size=0.28)
        grid_r, cells_r, types_r = make_class_grid(cell_size=0.28)
        grid_l.move_to([-3.6, 0.25, 0])
        grid_r.move_to([3.6, 0.25, 0])

        lbl_l = Text("All 20 unknown → Clear", font=FONT_SANS, font_size=18, color=COLOR_CLEAR, weight=BOLD).next_to(grid_l, UP, buff=0.14)
        lbl_r = Text("All 20 unknown → Cloudy", font=FONT_SANS, font_size=18, color=COLOR_CLOUD, weight=BOLD).next_to(grid_r, UP, buff=0.14)

        eq_min = MathTex(r"f_{\min} = \frac{C}{N} = 40\%", font_size=32, color=COLOR_CLEAR).next_to(grid_l, DOWN, buff=0.18)
        eq_max = MathTex(r"f_{\max} = \frac{C + U}{N} = 60\%", font_size=32, color=COLOR_CLOUD).next_to(grid_r, DOWN, buff=0.18)

        bar_track = Line([-2.2, 0, 0], [2.2, 0, 0], color=PANEL_BORDER, stroke_width=8)
        bar_fill = Line([-0.5, 0, 0], [0.5, 0, 0], color=COLOR_UNKNOWN, stroke_width=12)
        t40 = Text("40%", font=FONT_SANS, font_size=16, color=COLOR_CLEAR, weight=BOLD).next_to(bar_fill.get_start(), DOWN, buff=0.14)
        t60 = Text("60%", font=FONT_SANS, font_size=16, color=COLOR_CLOUD, weight=BOLD).next_to(bar_fill.get_end(), DOWN, buff=0.14)
        t0 = Text("0%", font=FONT_SANS, font_size=14, color=TEXT_MUTED).next_to(bar_track.get_start(), DOWN, buff=0.14)
        t100 = Text("100%", font=FONT_SANS, font_size=14, color=TEXT_MUTED).next_to(bar_track.get_end(), DOWN, buff=0.14)
        range_grp = VGroup(bar_track, bar_fill, t0, t40, t60, t100).move_to([0, -2.15, 0])

        bounds_note = make_badge("Missing-data bounds, not a statistical confidence interval", color=COLOR_UNKNOWN)
        bounds_note.move_to([0, 2.65, 0])

        t.play(FadeIn(header, sub, grid_l, grid_r, lbl_l, lbl_r, bounds_note), run_time=1.8)

        anims_lr = []
        for c, kind in zip(cells_l, types_l):
            if kind == "unknown":
                anims_lr.append(c[0].animate.set_fill(COLOR_CLEAR, opacity=0.88))
                anims_lr.append(FadeOut(c[1]))
        for c, kind in zip(cells_r, types_r):
            if kind == "unknown":
                anims_lr.append(c[0].animate.set_fill(COLOR_CLOUD, opacity=0.88))
                anims_lr.append(FadeOut(c[1]))

        t.play(*anims_lr, run_time=2.2)
        t.play(Write(eq_min), Write(eq_max), run_time=2.0)
        t.play(FadeIn(range_grp), run_time=1.6)
        t.finish()
        self._clear_scene(t)

    # -----------------------------------------------------------------------
    # Scene 10 (02:42-03:00): Fast testing via fault injection + closing
    # -----------------------------------------------------------------------
    def play_scene_10(self) -> None:
        t = SceneTimer(self, 10)
        self._start_audio(10)

        header = make_header("Fast Testing via Fault Injection", demo_badge=True)
        sub = make_subtitle(
            "We inject realistic radio dropouts into clean passes and compare Blind ML,",
            "Confidence Filtering, and our Pre-Inference Gate on error and skipped compute.",
        )

        # Left: 3 compared methods
        methods = VGroup(
            make_pipeline_node("1. Blind ML", "Predicts every pixel", width=3.4, height=0.78, accent=COLOR_ERROR),
            make_pipeline_node("2. Confidence Filter", "Runs model, then filters", width=3.4, height=0.78, accent=COLOR_UNKNOWN),
            make_pipeline_node("3. Pre-Inference Gate", "Skips bad rows BEFORE model", width=3.4, height=0.78, accent=ACCENT_CYAN),
        ).arrange(DOWN, buff=0.25).move_to([-4.0, 0.3, 0])

        # Right: Hypothetical risk-coverage plot
        axes = Axes(
            x_range=[0.1, 1.0, 0.3],
            y_range=[0.0, 1.0, 0.25],
            x_length=5.4,
            y_length=3.3,
            tips=False,
            axis_config={"color": TEXT_MUTED, "include_numbers": False, "stroke_width": 2},
        ).move_to([2.4, 0.1, 0])
        x_lbl = Text("Accepted coverage", font=FONT_SANS, font_size=14, color=TEXT_WHITE).next_to(axes.x_axis, DOWN, buff=0.14)
        y_lbl = Text("Error", font=FONT_SANS, font_size=14, color=TEXT_WHITE).next_to(axes.y_axis, LEFT, buff=0.12)

        c_blind = axes.plot(lambda x: 0.24 + 0.62 * (x ** 1.3), x_range=[0.2, 0.98], color=COLOR_ERROR, stroke_width=3)
        c_conf = axes.plot(lambda x: 0.17 + 0.50 * (x ** 1.4), x_range=[0.2, 0.98], color=COLOR_UNKNOWN, stroke_width=3)
        c_gate = axes.plot(lambda x: 0.10 + 0.34 * (x ** 1.5), x_range=[0.2, 0.98], color=ACCENT_CYAN, stroke_width=3.5)
        hypo = make_badge("Hypothetical curves", color=COLOR_UNKNOWN).move_to(axes.get_top() + [1.3, -0.22, 0])
        goal_q = make_badge("Lower error + faster runtime?", color=ACCENT_CYAN).move_to([2.4, 2.2, 0])

        t.play(FadeIn(header, sub, methods, axes, x_lbl, y_lbl, hypo, goal_q), run_time=2.0)
        t.play(Create(c_blind), Create(c_conf), Create(c_gate), run_time=2.2)
        t.wait(3.2)

        # Closing card on the real pass
        sat_end = ImageMobject(str(SAT_IMAGE_PATH))
        sat_end.height = 4.3
        sat_end.move_to([-3.2, 0.2, 0])

        end_title = Text(
            "Pre-Inference Abstention\nfor Satellite Cloud Detection",
            font=FONT_SANS,
            font_size=28,
            color=TEXT_WHITE,
            weight=BOLD,
            line_spacing=1.15,
        )
        motto = Text(
            "Skip broken data.\nKeep models simple.\nReport honest bounds.",
            font=FONT_SANS,
            font_size=22,
            color=ACCENT_CYAN,
            weight=BOLD,
            line_spacing=1.22,
        )
        credit = Text(
            "Research concept demonstration. Diagrams and curves are illustrative;\n"
            "no trained-model performance is claimed.",
            font=FONT_SANS,
            font_size=13,
            color=TEXT_MUTED,
            line_spacing=1.15,
        )
        end_right = VGroup(end_title, motto, credit).arrange(DOWN, aligned_edge=LEFT, buff=0.28).move_to([2.35, 0.25, 0])

        t.play(
            FadeOut(header, methods, axes, x_lbl, y_lbl, hypo, goal_q, c_blind, c_conf, c_gate),
            FadeIn(sat_end, end_right),
            run_time=1.4,
        )
        t.finish()
