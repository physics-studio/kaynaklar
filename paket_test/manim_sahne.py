from manim import *

class Deneme(Scene):
    def construct(self):
        top = Circle(radius=0.4, color=ORANGE, fill_opacity=0.8).shift(UP * 2)
        zemin = Line(LEFT * 4, RIGHT * 4).shift(DOWN * 2)
        ok = Arrow(UP * 2, UP * 0.5, color=RED)
        yazi = Text("F = m a").to_edge(UP)
        self.play(Create(zemin), Write(yazi))
        self.play(FadeIn(top), GrowArrow(ok))
        self.play(top.animate.shift(DOWN * 3.6), run_time=1.2, rate_func=rate_functions.ease_in_quad)
        self.wait(0.3)
