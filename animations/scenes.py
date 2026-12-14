"""Manim animations for the final presentation.

Render one scene (720p):   manim -qm animations/scenes.py ProtocolStacks
Render all (1080p):        bash animations/render_all.sh

Numbers shown come from src/ (link_budget.py, sidelink_load.py, latency_budget.py).
Only Text is used (no LaTeX needed).
"""
import sys
from pathlib import Path

import numpy as np
from manim import *

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import params as P            # noqa: E402
import propagation as prop    # noqa: E402

BG = "#0f1720"
BLUE_C = "#56B4E9"
ORANGE_C = "#E69F00"
GREEN_C = "#009E73"
RED_C = "#D55E00"
PINK_C = "#CC79A7"
GREY_C = "#9aa5b1"
config.background_color = BG


def label(s, size=22, color=WHITE, **kw):
    return Text(s, font_size=size, color=color, **kw)


# ---------------------------------------------------------------------------- 1
class ProtocolStacks(Scene):
    """Which protocol each link uses: PC5 (car-car, car-RSU) and Uu (car-network-edge)."""

    def stack(self, title, layers, color, width=4.6):
        boxes = VGroup()
        for name, sub in layers:
            r = RoundedRectangle(corner_radius=0.08, width=width, height=0.62,
                                 stroke_color=color, stroke_width=2,
                                 fill_color=color, fill_opacity=0.12)
            t = VGroup(label(name, 18), label(sub, 12, GREY_C)).arrange(DOWN, buff=0.04)
            if t.width > width - 0.15:
                t.scale_to_fit_width(width - 0.15)
            t.move_to(r)
            boxes.add(VGroup(r, t))
        boxes.arrange(DOWN, buff=0.08)
        head = label(title, 22, color).next_to(boxes, UP, buff=0.2)
        return VGroup(head, boxes)

    def construct(self):
        title = label("Who talks to whom, and with which protocols", 32).to_edge(UP)
        self.play(Write(title))

        pc5_layers = [
            ("Application", "green light advice, warnings, signal optimiser"),
            ("Facilities", "CAM · CPM · DENM · SPATEM · MAPEM · SREM · SSEM"),
            ("Security", "ETSI TS 103 097 signature, pseudonym certificate"),
            ("Networking & transport", "BTP + GeoNetworking (EN 302 636)"),
            ("Access: PC5 sidelink", "LTE-V2X / NR-V2X, 5.9 GHz, PDCP-RLC-MAC-PHY"),
        ]
        car = self.stack("Vehicle A", pc5_layers, BLUE_C).scale(0.85).to_edge(LEFT, buff=0.4)
        car.shift(DOWN * 0.4)
        other = self.stack("Vehicle B or RSU", pc5_layers, BLUE_C).scale(0.85)
        other.to_edge(RIGHT, buff=0.4).shift(DOWN * 0.4)
        self.play(FadeIn(car, shift=RIGHT), FadeIn(other, shift=LEFT))

        a_bot = car[1][-1].get_bottom() + DOWN * 0.15
        b_bot = other[1][-1].get_bottom() + DOWN * 0.15
        air = ArcBetweenPoints(a_bot, b_bot, angle=PI / 5, color=BLUE_C)
        air_lab = label("PC5: direct, no network needed, ~100 ms budget", 18, BLUE_C)
        air_lab.next_to(air, DOWN, buff=0.1)
        self.play(Create(air), FadeIn(air_lab))

        # a CAM travels down, across, up
        dot = Dot(color=ORANGE_C, radius=0.11)
        msg = label("CAM", 16, ORANGE_C)
        pkt = VGroup(dot, msg.next_to(dot, RIGHT, buff=0.05))
        pkt.move_to(car[1][0].get_left() + RIGHT * 0.3)
        self.play(FadeIn(pkt))
        for box in car[1][1:]:
            self.play(pkt.animate.move_to(box.get_left() + RIGHT * 0.3), run_time=0.35)
        self.play(MoveAlongPath(pkt, air.copy()), run_time=1.2)
        for box in reversed(other[1]):
            self.play(pkt.animate.move_to(box.get_right() + LEFT * 0.4), run_time=0.35)
        self.wait(0.5)

        explain = VGroup(
            label("Car → car (V2V):  CAM = position, speed, heading, up to 10 Hz", 20),
            label("                         DENM = hazard event,  CPM = objects my sensors see", 20),
            label("RSU → car (I2V):  SPATEM = light state and time to change,  MAPEM = lanes", 20),
            label("Bus → RSU:  SREM = priority request,  SSEM = answer", 20),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).scale(0.8).to_edge(DOWN, buff=0.2)
        self.play(FadeOut(air_lab), FadeOut(pkt))
        bg = BackgroundRectangle(explain, color=BG, fill_opacity=0.9, buff=0.1)
        self.play(FadeIn(bg), Write(explain), run_time=2.5)
        self.wait(2.5)
        self.play(*[FadeOut(m) for m in [car, other, air, explain, bg]])

        # ---- Uu path
        sub = label("Same messages over the 5G network (Uu) to the edge", 26, GREEN_C)
        sub.next_to(title, DOWN, buff=0.3)
        self.play(FadeIn(sub))
        uu_layers = [
            ("C-ITS message", "SREM / CAM, same ASN.1 as on PC5"),
            ("AMQP 1.0 over TLS", "C-Roads IP interface"),
            ("TCP / IP", "PDU session in the V2X slice (SST 4)"),
            ("SDAP-PDCP-RLC-MAC-PHY", "n78, 3.5 GHz, 5QI per flow"),
        ]
        bus = self.stack("Bus / ambulance", uu_layers, GREEN_C, width=3.6).scale(0.75)
        bus.to_edge(LEFT, buff=0.3).shift(DOWN * 0.6)
        nodes = VGroup(*[
            VGroup(RoundedRectangle(corner_radius=0.1, width=1.8, height=0.9, color=c,
                                    fill_opacity=0.15), label(n, 15))
            for n, c in [("gNB", GREEN_C), ("UPF\nat the edge", GREEN_C),
                         ("Corridor\nMEC app", ORANGE_C), ("Signal\ncontroller", PINK_C)]
        ]).arrange(RIGHT, buff=0.75)
        for g in nodes:
            g[1].move_to(g[0])
        nodes.next_to(bus, RIGHT, buff=0.6)
        self.play(FadeIn(bus, shift=RIGHT))
        self.play(LaggedStart(*[FadeIn(n) for n in nodes], lag_ratio=0.25))
        links = ["Uu radio", "N3 (GTP-U)", "N6 (IP)", "UNE 135401 /\nvendor protocol"]
        arrows = VGroup()
        start = bus.get_right()
        pts = [start] + [n.get_left() for n in nodes]
        for i, (a, b) in enumerate(zip([bus] + list(nodes[:-1]), nodes)):
            arr = Arrow(a.get_right(), b.get_left(), buff=0.05, stroke_width=3,
                        color=GREY_C, max_tip_length_to_length_ratio=0.2)
            t = label(links[i], 12, GREY_C).next_to(arr, DOWN, buff=0.5)
            arrows.add(VGroup(arr, t))
        self.play(LaggedStart(*[GrowArrow(a[0]) for a in arrows], lag_ratio=0.3),
                  LaggedStart(*[FadeIn(a[1]) for a in arrows], lag_ratio=0.3))
        dot = Dot(color=ORANGE_C, radius=0.12).move_to(bus.get_right())
        self.play(FadeIn(dot))
        for n in nodes:
            self.play(dot.animate.move_to(n.get_center()), run_time=0.6)
        self.play(FadeOut(dot), run_time=0.3)  # delivered: don't leave the dot over the controller label
        note = label("Used when the vehicle is out of PC5 range (ambulance 500 m away)", 20)
        note.to_edge(DOWN, buff=0.4)
        self.play(Write(note))
        self.wait(3)


# ---------------------------------------------------------------------------- 2
class LinkBudget(Scene):
    """A car drives away from the RSU; the budget bars update live."""

    def construct(self):
        p = P.PC5
        title = label("Link budget: vehicle → RSU on PC5 at 5.9 GHz", 32).to_edge(UP)
        self.play(Write(title))

        street = Line(LEFT * 6.3, RIGHT * 6.3, color=GREY_C).shift(UP * 1.6)
        rsu = VGroup(Line(ORIGIN, UP * 0.8, color=WHITE),
                     Triangle(color=BLUE_C, fill_opacity=1).scale(0.15).shift(UP * 0.9))
        rsu.move_to(street.get_left() + RIGHT * 0.3 + UP * 0.45)
        rsu_l = label("RSU", 18, BLUE_C).next_to(rsu, UP, buff=0.05)
        d = ValueTracker(20)
        x_of = lambda dist: street.get_left()[0] + 0.3 + (dist / 1000) * 12.0  # 1 km = 12 units
        car = always_redraw(lambda: RoundedRectangle(
            corner_radius=0.05, width=0.5, height=0.22, color=ORANGE_C, fill_opacity=1
        ).move_to([x_of(d.get_value()), street.get_y() + 0.12, 0]))
        dist_l = always_redraw(lambda: label(f"{d.get_value():.0f} m", 18).next_to(car, UP))
        ticks = VGroup(*[VGroup(Line(UP * 0.08, DOWN * 0.08, color=GREY_C).move_to(
            [x_of(m), street.get_y(), 0]), label(f"{m}", 12, GREY_C).move_to(
            [x_of(m), street.get_y() - 0.25, 0])) for m in (100, 250, 500, 750, 1000)])
        self.play(Create(street), FadeIn(rsu), FadeIn(rsu_l), FadeIn(ticks), FadeIn(car),
                  FadeIn(dist_l))

        eirp = p["ue_tx_dbm"] + p["ue_ant_dbi"] - p["misc_loss_db"]
        noise = -174 + 10 * np.log10(10.8e6) + p["rsu_nf_db"]
        req = 0.0
        margins = 1.28 * 4.0 + p["interference_margin_db"]

        def rx(dist):
            return eirp + p["rsu_ant_dbi"] - float(prop.umi_los(dist, 5.9, p["h_rsu_m"], 1.5))

        # vertical dBm axis
        ax = NumberLine(x_range=[-120, 30, 10], length=4.6, rotation=PI / 2,
                        include_numbers=False, color=GREY_C).shift(LEFT * 4.2 + DOWN * 1.0)
        ax_t = VGroup(*[label(f"{v}", 12, GREY_C).next_to(ax.n2p(v), LEFT, buff=0.1)
                        for v in range(-120, 31, 30)])
        ax_l = label("dBm", 16, GREY_C).next_to(ax, UP, buff=0.1)
        self.play(Create(ax), FadeIn(ax_t), FadeIn(ax_l))

        def hbar(val, color, x, txt):
            top = ax.n2p(val)
            bot = ax.n2p(-120)
            r = Rectangle(width=0.9, height=max(top[1] - bot[1], 0.01), color=color,
                          fill_opacity=0.7, stroke_width=0)
            r.move_to([x, (top[1] + bot[1]) / 2, 0])
            t = label(txt, 14).next_to(r, DOWN, buff=0.1)
            return VGroup(r, t)

        tx_bar = hbar(eirp, BLUE_C, -3.2, "EIRP 24.5 dBm")
        self.play(FadeIn(tx_bar))
        noise_line = DashedLine(ax.n2p(noise) + RIGHT * 0.1, ax.n2p(noise) + RIGHT * 3.4,
                                color=GREY_C)
        noise_t = label(f"noise floor {noise:.0f} dBm (10.8 MHz)", 14, GREY_C)
        noise_t.next_to(noise_line, RIGHT, buff=0.15).shift(DOWN * 0.12)
        need = noise + req + margins
        need_line = DashedLine(ax.n2p(need) + RIGHT * 0.1, ax.n2p(need) + RIGHT * 3.4,
                               color=RED_C)
        need_t = label("needed: noise + SNR 0 dB + 8 dB margins", 14, RED_C)
        need_t.next_to(need_line, RIGHT, buff=0.15).shift(UP * 0.12)
        self.play(Create(noise_line), FadeIn(noise_t), Create(need_line), FadeIn(need_t))

        rx_bar = always_redraw(lambda: hbar(rx(d.get_value()),
                                            GREEN_C if rx(d.get_value()) > need else RED_C,
                                            -1.6, "received"))
        pl_t = always_redraw(lambda: label(
            f"path loss {eirp + p['rsu_ant_dbi'] - rx(d.get_value()):.0f} dB", 20)
            .move_to([3.6, 0.3, 0]))
        mg_t = always_redraw(lambda: label(
            f"margin {rx(d.get_value()) - need:+.0f} dB",
            26, GREEN_C if rx(d.get_value()) > need else RED_C).move_to([3.6, -0.3, 0]))
        self.play(FadeIn(rx_bar), FadeIn(pl_t), FadeIn(mg_t))
        self.play(d.animate.set_value(133), run_time=2.5)
        blk = label("one Eixample block: plenty to spare", 20, GREEN_C).move_to([3.6, 0.9, 0])
        self.play(FadeIn(blk))
        self.wait(1)
        self.play(FadeOut(blk))
        self.play(d.animate.set_value(1000), run_time=6, rate_func=linear)
        end = label("In line of sight the link closes to ~580 m.\n"
                    "Around a corner (NLOS) only ~115 m: put the RSU at the junction.", 20)
        end.scale_to_fit_width(6.0).move_to([3.4, 0.9, 0])
        self.play(d.animate.set_value(579), run_time=2)
        self.play(Write(end))
        self.wait(3)


# ---------------------------------------------------------------------------- 3
class SidelinkCongestion(Scene):
    """Cars fill the RSU range; the resource grid saturates; DCC slows everyone down."""

    def construct(self):
        title = label("One sidelink channel, many cars", 32).to_edge(UP)
        self.play(Write(title))

        # left: street grid with RSU
        grid = VGroup()
        for k in range(-3, 4):
            grid.add(Line([k * 0.55 - 3.6, -2.6, 0], [k * 0.55 - 3.6, 2.2, 0],
                          color=GREY_C, stroke_width=1))
            grid.add(Line([-5.4, k * 0.55 - 0.2, 0], [-1.8, k * 0.55 - 0.2, 0],
                          color=GREY_C, stroke_width=1))
        center = np.array([-3.6, -0.2, 0])
        rng = Circle(radius=1.9, color=BLUE_C, stroke_width=2).move_to(center)
        rsu = Triangle(color=BLUE_C, fill_opacity=1).scale(0.12).move_to(center)
        r_l = label("300 m", 16, BLUE_C).next_to(rng, UP, buff=0.05)
        self.play(Create(grid), Create(rng), FadeIn(rsu), FadeIn(r_l))

        # right: resource grid 5 subchannels x 20 slots (= 10 ms shown)
        cols, rows = 20, 5
        cells = VGroup(*[Square(0.27, stroke_width=1, stroke_color=GREY_C)
                         for _ in range(cols * rows)]).arrange_in_grid(rows, cols, buff=0.02)
        cells.move_to([2.9, 0.6, 0])
        g_l = label("slots (time) →", 14, GREY_C).next_to(cells, DOWN, buff=0.08)
        s_l = label("sub-\nchannels", 14, GREY_C).next_to(cells, LEFT, buff=0.1)
        self.play(FadeIn(cells), FadeIn(g_l), FadeIn(s_l))

        cbr = ValueTracker(0)
        bar_bg = Rectangle(width=5.4, height=0.3, color=GREY_C).move_to([2.9, -1.4, 0])
        bar = always_redraw(lambda: Rectangle(
            width=max(5.4 * min(cbr.get_value(), 1.0), 0.01), height=0.3, stroke_width=0,
            fill_opacity=0.9,
            fill_color=GREEN_C if cbr.get_value() < 0.65 else (ORANGE_C if cbr.get_value() <= 1
                                                              else RED_C))
            .align_to(bar_bg, LEFT).set_y(-1.4))
        cbr_t = always_redraw(lambda: label(f"channel busy ratio {cbr.get_value():.2f}", 20)
                              .next_to(bar_bg, DOWN, buff=0.15))
        self.play(FadeIn(bar_bg), FadeIn(bar), FadeIn(cbr_t))

        rng_np = np.random.default_rng(3)

        def car_dots(n):
            pts = []
            while len(pts) < n:
                lane = rng_np.integers(-3, 4)
                t = rng_np.uniform(-1.9, 1.9)
                p = center + (np.array([lane * 0.55, t, 0]) if rng_np.random() < 0.5
                              else np.array([t, lane * 0.55, 0]))
                if np.linalg.norm(p - center) < 1.85:
                    pts.append(p)
            return VGroup(*[Dot(p, radius=0.035, color=ORANGE_C) for p in pts])

        def fill(load, color):
            k = int(min(load, 1.0) * len(cells))
            idx = rng_np.permutation(len(cells))[:k]
            anims = [cells[i].animate.set_fill(color, 0.85) for i in idx]
            if load > 1.0:   # collisions: some cells double-booked
                anims += [cells[i].animate.set_fill(RED_C, 0.95)
                          for i in rng_np.permutation(len(cells))[:int((load - 1) * 25)]]
            return anims

        n_txt = label("", 20)
        steps = [(90, 0.45, "free flow, 30% equipped: 90 cars, 10 Hz"),
                 (300, 0.76, "peak, 30% equipped: 300 cars at 10 Hz"),
                 (600, 1.51, "jam, 30% equipped: 600 cars at 10 Hz → collisions")]
        dots = VGroup()
        for n, load, txt in steps:
            new = car_dots(n // 6)
            new_txt = label(txt, 20).move_to([0, -3.3, 0])
            self.play(FadeIn(new, lag_ratio=0.02), Transform(n_txt, new_txt),
                      *[c.animate.set_fill(opacity=0) for c in cells], run_time=1.2)
            dots.add(new)
            self.play(*fill(load, BLUE_C), cbr.animate.set_value(load), run_time=1.5)
            self.wait(0.8)

        dcc = label("Congestion control: each car measures CBR and slows to 4.3 Hz", 20,
                    GREEN_C).move_to([0, -3.3, 0])
        self.play(Transform(n_txt, dcc), *[c.animate.set_fill(opacity=0) for c in cells])
        self.play(*fill(0.65, GREEN_C), cbr.animate.set_value(0.65), run_time=1.5)
        self.wait(1)
        last = label("16QAM fits 2 messages per slot → twice the cars at the same CBR", 20)
        last.move_to([0, -3.3, 0])
        self.play(Transform(n_txt, last))
        self.wait(3)


# ---------------------------------------------------------------------------- 4
class AmbulancePreemption(Scene):
    """Ambulance 500 m up Balmes: request over Uu, junctions clear in sequence."""

    def construct(self):
        title = label("Ambulance on Carrer Balmes: request over 5G, green ahead", 30)
        title.to_edge(UP)
        self.play(Write(title))

        gaps = list(reversed(P.JUNCTION_GAPS_M))
        pos = np.concatenate([[0.0], np.cumsum(gaps)])          # from Diagonal, metres
        names = ["Diagonal", "París", "Còrsega", "Rosselló", "Provença", "Mallorca",
                 "València", "Aragó", "Consell de Cent", "Diputació", "Gran Via"]
        start_m = -500.0
        scale = 12.0 / (pos[-1] - start_m)
        X = lambda m: -6.2 + (m - start_m) * scale
        road = Line([X(start_m), 0, 0], [X(pos[-1]), 0, 0], color=GREY_C, stroke_width=6)
        self.play(Create(road))
        lights, labels = VGroup(), VGroup()
        for m, n in zip(pos, names):
            l = Circle(0.13, color=WHITE, fill_color=RED_C, fill_opacity=1).move_to([X(m), 0.5, 0])
            lights.add(l)
            labels.add(label(n, 11, GREY_C).rotate(PI / 4).next_to(l, UP, buff=0.05)
                       .shift(RIGHT * 0.15))
        self.play(LaggedStart(*[FadeIn(l) for l in lights], lag_ratio=0.05), FadeIn(labels))

        gnb = VGroup(Line(DOWN * 0.6, UP * 0.3, color=GREEN_C),
                     Triangle(color=GREEN_C, fill_opacity=1).scale(0.15).shift(UP * 0.35))
        gnb.move_to([X(-150), -1.7, 0])
        edge = VGroup(RoundedRectangle(corner_radius=0.1, width=2.2, height=0.7, color=ORANGE_C,
                                       fill_opacity=0.2), label("corridor MEC", 16))
        edge[1].move_to(edge[0])
        edge.move_to([X(700), -2.4, 0])
        self.play(FadeIn(gnb), FadeIn(edge))

        amb_m = ValueTracker(start_m - 200)
        amb = always_redraw(lambda: VGroup(
            RoundedRectangle(corner_radius=0.04, width=0.42, height=0.2, color=WHITE,
                             fill_opacity=1),
            label("+", 16, RED_C)).move_to([X(amb_m.get_value()), -0.0, 0]))
        clock = ValueTracker(0)
        clock_t = always_redraw(lambda: label(f"t = {clock.get_value():4.1f} s", 22)
                                .to_corner(DR))
        self.play(FadeIn(amb), FadeIn(clock_t))
        v = 50 / 3.6
        self.play(amb_m.animate.set_value(start_m), run_time=1)

        # request at 300 m before Diagonal... sent over Uu
        req = label("SREM priority request, 0.16 s end to end", 18, ORANGE_C)
        req.move_to([X(start_m) + 2.2, -0.6, 0])
        w1 = Arrow(amb.get_bottom(), gnb.get_top(), buff=0.1, color=GREEN_C, stroke_width=3)
        w2 = Arrow(gnb.get_right(), edge.get_left(), buff=0.1, color=GREEN_C, stroke_width=3)
        self.play(GrowArrow(w1), FadeIn(req), run_time=0.6)
        self.play(GrowArrow(w2), run_time=0.6)
        fan = VGroup(*[Line(edge.get_top(), lights[i].get_bottom(), color=ORANGE_C,
                            stroke_width=1.5, stroke_opacity=0.6) for i in range(4)])
        self.play(LaggedStart(*[Create(f) for f in fan], lag_ratio=0.2), run_time=1)
        expl = label("Cross streets: min green → amber 3 s → all-red 2 s, then green for us",
                     18).to_edge(DOWN, buff=0.15)
        self.play(FadeIn(expl))

        # drive through: each light turns green ~12 s before the ambulance reaches it
        total = (pos[-1] - start_m) / v
        speed_up = 6.0
        events = []
        for i, m in enumerate(pos):
            t_arr = (m - start_m) / v
            events.append((max(t_arr - 20, 1.0), i))
        events.sort()
        t_now = 0.0
        for t_ev, i in events:
            if t_ev > t_now:
                self.play(amb_m.animate.set_value(start_m + v * t_ev),
                          clock.animate.set_value(t_ev),
                          run_time=(t_ev - t_now) / speed_up, rate_func=linear)
                t_now = t_ev
            self.play(lights[i].animate.set_fill(GREEN_C), run_time=0.15)
        self.play(amb_m.animate.set_value(pos[-1]), clock.animate.set_value(total),
                  run_time=(total - t_now) / speed_up, rate_func=linear)
        self.play(FadeOut(fan), FadeOut(w1), FadeOut(w2), FadeOut(req), FadeOut(gnb),
                  FadeOut(edge))
        summ = label("The network takes 0.16 s. The signal timings take ~12 s.\n"
                     "Sending the request 500 m early is what makes it work.", 22)
        summ.move_to([0, -1.2, 0])
        self.play(Write(summ))
        self.wait(3)
