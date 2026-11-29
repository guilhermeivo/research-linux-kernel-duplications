"""
manim -qh --fps 30 manim.py
"""
from math import log10

from manim import *

BG, FG = "#0E1A20", "#E8EEF0"
TEAL, ORANGE, GREEN, RED, GREY = "#2C6478", "#E8923A", "#3FB27F", "#D9534F", "#6B7C85"
MONO = "JetBrains Mono"
SANS = "JetBrains Mono"

config.background_color = BG
Text.set_default(font=SANS, color=FG)


def fn_box(title, lines, color=TEAL):
    formatted_text = "\n".join(lines).replace("\t", "    ")

    body = Text(
        formatted_text,
        font_size=22,
        line_spacing=0.1,
        disable_ligatures=True,
    )

    box = SurroundingRectangle(
        body, color=color, buff=0.3, corner_radius=0.12,
        fill_color=color, fill_opacity=0.12,
    )
    tag = Text(title, font_size=20, color=color).next_to(box, UP, aligned_edge=LEFT)
    return VGroup(box, body, tag)



class CopyPasteBug(Scene):
    def construct(self):
        square_background = Rectangle(
            width=5.45,
            height=3.2,
            fill_color=BG,
            color=BG,
            fill_opacity=1,
        ).to_edge(LEFT, buff=1.0)
        square_background.set_z_index(9)
        self.add(square_background)

        src = [
            "void init_device_v11(void)\n",
            "{\n"
            "\twrite_reg(REG_A, 0x35);\n",
            "\twrite_reg(REG_B, 0x11);\n",
            "\twrite_reg(REG_C, 0x01);\n",
            "}"
        ]
        a = fn_box("driver_device_v11.c", src).to_edge(LEFT, buff=1.0)
        a.set_z_index(10)
        self.play(FadeIn(a))
        self.wait(0.5)

        src = [
            "void init_device_v12(void)\n",
            "{\n"
            "\twrite_reg(REG_A, 0x35);\n",
            "\twrite_reg(REG_B, 0x11);\n",
            "\twrite_reg(REG_C, 0x01);\n",
            "}"
        ]
        b = fn_box("driver_device_v12.c", src).to_edge(RIGHT, buff=1.0)
        b.set_z_index(5)

        a_invisible = a.copy().set_opacity(0).shift(RIGHT)
        a_invisible.set_z_index(5)
        self.play(TransformFromCopy(a_invisible, b), run_time=1.5)
        self.wait(2.0)

        src = [
            "void init_device_v11(void)\n",
            "{\n"
            "\twrite_reg(REG_A, 0x35);\n",
            "\twrite_reg(REG_B, 0x35);\n",
            "\twrite_reg(REG_C, 0x01);\n",
            "}"
        ]
        a_fix = fn_box("driver_device_v11.c", src).to_edge(LEFT, buff=1.0)
        a_fix.set_z_index(10)

        fix = Text("correção do bug", font_size=28, color=GREEN).to_edge(UP, buff=0.7)
        self.play(FadeIn(fix), FadeOut(a), FadeIn(a_fix))
        self.remove(a)
        self.play(a_fix[0].animate.set_color(GREEN).set_fill(GREEN, 0.22))
        self.wait(0.6)

        warn = Text("esquecida", font_size=28, color=RED).next_to(b, DOWN, buff=0.5)
        self.play(b[0].animate.set_color(RED).set_fill(RED, 0.25), Write(warn))
        self.play(Indicate(b[0], color=RED, scale_factor=1.05))
        self.wait(1.5)

        self.play(FadeOut(fix), FadeOut(warn))
        self.wait(1.5)


class Pipeline(Scene):
    def construct(self):
        steps = [
            "clonar os\n7 repositórios",
            "build em 2 versões\n×\n2 limiares"
        ]
        boxes = VGroup(*[
            VGroup(
                RoundedRectangle(corner_radius=0.12, width=4.0, height=2.0, color=GREY),
                Paragraph(s, font_size=24, line_spacing=0.9, alignment="center"),
            )
            for s in steps
        ]).arrange(RIGHT, buff=1.0).scale(0.9)
        arrows = VGroup(*[
            Arrow(boxes[i].get_right(), boxes[i + 1].get_left(), buff=0.05,
                  color=GREY, stroke_width=3, max_tip_length_to_length_ratio=0.4)
            for i in range(1)
        ])
        self.add(boxes, arrows)
        for b in boxes:
            self.play(b[0].animate.set_color(TEAL).set_fill(TEAL, 0.25), run_time=0.6)
            self.wait(4.0)


class LinuxTime(Scene):
    def construct(self):
        T0, T1, W = 347_919, 1_017, 11.0
        s = ValueTracker(log10(T0))
        secs = lambda: 10 ** s.get_value()

        def fmt(x):
            x = round(x)
            if x >= 86_400:
                return f"{x / 86_400:.1f} dias".replace(".", ",")
            if x >= 3_600:
                return f"{x / 3_600:.1f} h".replace(".", ",")
            return f"{x // 60} min {x % 60:02d} s"

        anchor = LEFT * 5.8
        bar = always_redraw(lambda: Rectangle(
            width=max(W * secs() / T0, 0.04), height=0.9,
            color=TEAL, fill_color=TEAL, fill_opacity=0.9,
        ).move_to(anchor, aligned_edge=LEFT))
        clock = always_redraw(lambda: Text(
            fmt(secs()), font=MONO, font_size=54, color=ORANGE,
        ).next_to(bar, UP, buff=0.6, aligned_edge=LEFT))

        title = Text("kernel Linux · v0.5.1 → v0.7.0-rc", font_size=30)

        self.play(Write(title))
        self.play(title.animate.move_to(ORIGIN))
        self.play(title.animate.to_edge(UP))
        self.wait(1.5)
        self.add(bar, clock)
        self.wait(1.5)
        self.play(s.animate.set_value(log10(T1)), run_time=4.5, rate_func=smooth)
        self.wait(2)


class EarlyStop(Scene):
    def construct(self):
        K = 2
        rows = [
            [0, 1, 2, 3, 4, 5],
            [1, 1, 2, 3, 4, 5],
            [2, 2, 2, 3, 4, 5],
            [3, 3, 3, 3, 4, 5],
            [4, 4, 4, 4, 4, 5],
            [5, 5, 5, 5, 5, 5],
        ]
        grid = VGroup(*[
            VGroup(*[Text(str(v), font=MONO, font_size=30) for v in r]).arrange(RIGHT, buff=0.6)
            for r in rows
        ]).arrange(DOWN, buff=0.35).shift(LEFT * 2)
        grid.set_opacity(0.25)
        limit = Text(f"limite permitido = {K}", font=MONO, font_size=30, color=ORANGE).to_corner(UR, buff=1.2)
        header = Text("distância de edição (programação dinâmica)", font_size=28).to_edge(UP)
        self.play(FadeIn(header), FadeIn(grid), FadeIn(limit))

        for i, r in enumerate(rows[:4]):
            self.play(grid[i].animate.set_opacity(1), run_time=0.6)
            m = min(r)
            col = GREEN if m <= K else RED
            box = SurroundingRectangle(grid[i][r.index(m)], color=col, buff=0.12)
            label = f"mín = {m}" + ("" if m <= K else f"  >  {K}")
            lab = Text(label, font=MONO, font_size=26, color=col)
            lab.next_to(grid, RIGHT, buff=0.8).align_to(grid[i], DOWN)
            self.play(Create(box), FadeIn(lab), run_time=0.6)
            self.wait(0.4)

        cross = Cross(VGroup(*grid[4:]), stroke_color=RED, stroke_width=8)
        msg = Text("par descartado: não alcança o limiar", font_size=30, color=RED).to_edge(DOWN, buff=0.8)
        self.play(Create(cross), Write(msg))
        self.wait(2)


class CPythonTimeline(Scene):
    def construct(self):
        GAP = "meses depois"
        line = Line(LEFT * 5.5, RIGHT * 5.5, color=GREY)
        p1 = Dot(LEFT * 4.5, color=GREEN, radius=0.14)
        p2 = Dot(RIGHT * 4.5, color=RED, radius=0.14)

        def label(h, t, c):
            return VGroup(
                Paragraph(h, font=MONO, font_size=24, alignment="center"),
                Paragraph(t, font_size=24, color=c, alignment="center"),
            ).arrange(DOWN, buff=0.15)

        l1 = label("8060aa5d7dd", "corrige 3 funções\ncopiadas", GREEN).next_to(p1, UP, buff=0.4)
        l2 = label("23180c50082", "corrige a quarta", GREEN).next_to(p2, UP, buff=0.4)
        brace = Brace(Line(p1.get_center(), p2.get_center()), DOWN, color=ORANGE)
        gap = Text(GAP, font_size=32, color=ORANGE).next_to(brace, DOWN, buff=0.2)

        self.play(Create(line))
        self.wait(1)
        self.play(FadeIn(p1), FadeIn(l1))
        self.wait(3)
        self.play(FadeIn(p2, scale=0.5))
        self.play(GrowFromCenter(brace), FadeIn(gap))
        self.wait(1)
        self.play(FadeIn(l2), p2.animate.set_color(GREEN))
        self.wait(2)


class Scoreboard(Scene):
    def construct(self):
        self.camera.background_color = BG

        first_element = VGroup(
            Text("7", font_size=54, color=FG),
            Text("projetos", font_size=26, color=GREY),
        ).arrange(RIGHT, buff=0.25, aligned_edge=DOWN)

        second_element = VGroup(
            Text("5", font_size=54, color=FG),
            Text("versões", font_size=26, color=GREY),
        ).arrange(RIGHT, buff=0.25, aligned_edge=DOWN)

        down_element = VGroup(
            Text("4 dias → 17 min", font_size=54, color=ORANGE),
            Text("kernel Linux", font_size=26, color=GREY),
        ).arrange(DOWN, buff=0.25)

        top_row = VGroup(first_element, second_element).arrange(RIGHT, buff=1.5)
        top_row.move_to(UP * 1.6)
        down_element.next_to(top_row, DOWN, buff=1.0)

        foot = Text(
            "taxa de sucesso: 71% → 86%",
            font_size=28, color=GREEN,
        ).to_edge(DOWN, buff=0.9)

        self.play(FadeIn(first_element, shift=UP * 0.3), run_time=0.7)
        self.wait(1.2)

        self.play(FadeIn(second_element, shift=UP * 0.3), run_time=0.7)
        self.wait(6.0)

        self.play(FadeIn(down_element, shift=UP * 0.3), run_time=0.7)
        self.wait(1.2)

        self.play(FadeIn(foot, shift=UP * 0.3), run_time=0.7)
        self.wait(2)
