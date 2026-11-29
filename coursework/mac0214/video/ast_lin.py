from manim import *
import numpy as np

BG, FG = "#0E1A20", "#E8EEF0"
TEAL, ORANGE, GREEN, RED, GREY = "#2C6478", "#E8923A", "#3FB27F", "#D9534F", "#6B7C85"
MONO = "JetBrains Mono"
SANS = "JetBrains Mono"

config.background_color = BG
Text.set_default(font=SANS, color=FG)

NODES = {
    "FuncDef": ("FuncDef", (0.0,  2.5),  ["Type", "Declarator", "Body"]),
    "Type": ("Type", (-2.5,  0.5), []),
    "Declarator":   ("Declarator", (0.0,  0.5), ["Params"]),
    "Body": ("Body", (2.5,  0.5), []),
    "Params": ("Params", (0.0,  -1.5), []),
}
ROOT = "FuncDef"
R = 0.42


def pre_order(k=ROOT):
    out = [k]
    for c in NODES[k][2]:
        out += pre_order(c)
    return out


class ASTLinearization(Scene):
    def construct(self):
        self.label = None
        self.code = None
        self.chips = []

        self.build_tree()

        self.run_walk()
        self.wait(1.2)
        self.reset()

    def build_tree(self):
        # title
        title = Text("Linearização de AST", font_size=24).to_edge(LEFT, buff=0.2).to_corner(UL, buff=0.4)

        # tree
        self.nodes, self.node_pos, self.base, self.edges = {}, {}, {}, []

        for k, (lab, (x, y), kids) in NODES.items():
            pos = np.array([x, y, 0.0])
            col = TEAL if kids else GREY
            text = Text(lab, font_size=30)
            node = VGroup(text).move_to(pos)
            self.nodes[k], self.node_pos[k], self.base[k] = node, pos, col

        for k, (_, _, kids) in NODES.items():
            for c in kids:
                self.edges.append(
                    Line(
                        self.node_pos[k],
                        self.node_pos[c],
                        buff=R,
                        color=GREY,
                        stroke_width=2.5
                    )
                )

        self.cursor = Circle(radius=0.05, color=ORANGE, stroke_width=5)
        self.cursor.next_to(self.nodes[ROOT], LEFT, buff=0.1).set_z_index(5)

        # array
        n = len(NODES)
        self.slots = VGroup(*[
            Rectangle(width=2.5, height=0.8, color=GREY, stroke_width=2)
                .move_to([(i - (n - 1) / 2) * (2.5 + 0.15), -3.05, 0])
                for i in range(n)
        ])
        idx = VGroup(*[
            Text(str(i), font_size=20, color=GREY).next_to(s, DOWN, buff=0.12)
                for i, s in enumerate(self.slots)
        ])

        self.play(
            Write(title),
            # tree
            LaggedStart(*[Create(e) for e in self.edges], lag_ratio=0.12),
            LaggedStart(
                *[GrowFromCenter(self.nodes[k]) for k in pre_order()], lag_ratio=0.15
            ),
            # array
            FadeIn(self.slots, lag_ratio=0.08), FadeIn(idx, lag_ratio=0.08),
            run_time=2.2,
        )
        self.wait(0.5)

    def goto(self, k):
        target = self.node_pos[k]
        node = self.nodes[k]
        if np.allclose(self.cursor.get_center(), target):
            return
        self.play(self.cursor.animate.next_to(node, LEFT, buff=0.1), run_time=0.40)

    def emit(self, k):
        i = len(self.chips)
        chip = self.nodes[k].copy()
        self.chips.append(chip)
        self.play(
            chip.animate.scale(0.8).move_to(self.slots[i].get_center()),
            self.nodes[k][0].animate.set_stroke(GREEN, 4),
            run_time=0.5,
        )

    def run_walk(self):
        if self.cursor not in self.mobjects:
            self.play(FadeIn(self.cursor, scale=1.5))

        def rec(k):
            self.goto(k)
            self.emit(k)
            for c in NODES[k][2]:
                rec(c)
                self.goto(k)

        rec(ROOT)

    def reset(self):
        self.play(
            FadeOut(*self.chips),
            *[n[0].animate.set_stroke(self.base[k], 3) for k, n in self.nodes.items()],
            self.cursor.animate.next_to(self.nodes[ROOT], LEFT, buff=0.1),
            run_time=0.8,
        )
        self.chips = []
