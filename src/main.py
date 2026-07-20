#!/usr/bin/env python3

import gi
import math
import hashlib

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Gtk, Adw, Gdk, GLib


PHI = (1 + math.sqrt(5)) / 2
GOLDEN_ANGLE = 2 * math.pi * (1 - 1 / PHI)


class SpiralArea(Gtk.DrawingArea):

    def __init__(self):
        super().__init__()

        self.points = []
        self.rotation = 0
        self.time = 0

        self.set_hexpand(True)
        self.set_vexpand(True)

        self.set_draw_func(self.draw)

        GLib.timeout_add(
            16,
            self.animate
        )

    def animate(self):

        #self.rotation += 0.005
        self.rotation += 0.0005
        self.time += 0.05

        self.queue_draw()

        return True


    def add_points(self, count=100, seed=""):

        self.points.clear()

        # Convert seed text into a repeatable number
        seed_hash = hashlib.sha256(
            seed.encode()
        ).hexdigest()

        seed_value = int(seed_hash[:8], 16) / 0xffffffff

        for n in range(count):

            theta = (n + seed_value) * GOLDEN_ANGLE

            radius = 2 * math.exp(0.035 * n)
            #radius = 2 * math.sqrt(n)

            x = radius * math.cos(theta)
            y = radius * math.sin(theta)

            value = ((n + seed_value) / PHI) % 1

            self.points.append((x, y, value))

        self.queue_draw()


    def draw(self, area, cr, width, height):

        cr.set_source_rgb(0.1, 0.1, 0.1)
        cr.paint()

        cr.translate(
            width / 2,
            height / 2
        )

        cr.rotate(self.rotation)

        cr.set_source_rgb(1, 1, 1)

        for x, y, value in self.points:

            brightness = (
                math.sin(self.time + value * 20) + 1
            ) / 2

            brightness = 0.3 + brightness * 0.7

            cr.set_source_rgb(
                brightness,
                brightness,
                brightness
            )

            cr.arc(
                x,
                y,
                1.5,
                0,
                2 * math.pi
            )

            cr.fill()


class GoldenRandomWindow(Adw.ApplicationWindow):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.set_title("Golden Random")
        self.set_default_size(800, 800)

        self.spiral = SpiralArea()

        self.seed_entry = Gtk.Entry()

        self.seed_entry.set_placeholder_text(
            "Enter seed..."
        )

        self.seed_entry.set_text(
            "golden"
        )

        button = Gtk.Button(
            label="Generate Spiral"
        )

        button.connect(
            "clicked",
            self.add_point
        )

        header = Adw.HeaderBar()
        header.set_title_widget(
            Gtk.Label(label="Golden Random")
        )

        self.readout = Gtk.Label(
            label="Ready"
        )

        self.readout.set_wrap(True)
        self.readout.set_xalign(0)

        box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=10
        )

        box.append(header)
        box.append(self.seed_entry)
        box.append(self.spiral)
        # box.append(self.readout)
        box.append(button)

        self.set_content(box)


    def add_point(self, button):

        seed = self.seed_entry.get_text()

        self.spiral.add_points(
            1000,
            seed
        )

        values = [
            f"{value:.6f}"
            for x, y, value in self.spiral.points[-1000:]
        ]

        self.readout.set_text(
            "\n".join(values)
        )

class GoldenRandomApp(Adw.Application):

    def __init__(self):

        super().__init__(
            application_id="com.grant.GoldenRandom"
        )


    def do_activate(self):

        window = self.props.active_window

        if not window:
            window = GoldenRandomWindow(
                application=self
            )

        window.present()



app = GoldenRandomApp()
app.run()
