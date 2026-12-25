# SPDX-License-Identifier: GPL-3.0-or-later

"""Optional GTK 4 frontend for Sandbox."""

from math import hypot, tau
from time import monotonic

from game.clearances import Clearance, ClearanceType
from game.game_state import GameState
from sandbox.presets import PRESETS

RADAR_WIDTH, RADAR_HEIGHT = 700, 590
GATES = (
    ("NORTH", 270, 8, 430, 8, 326, 27),
    ("SOUTH", 270, 582, 430, 582, 326, 573),
    ("WEST", 8, 215, 8, 375, 18, 295),
    ("EAST", 692, 215, 692, 375, 649, 295),
)


class GtkUnavailable(RuntimeError):
    """GTK or its graphical display could not be initialized."""


def run():
    try:
        import gi

        gi.require_version("Gtk", "4.0")
        gi.require_version("Gdk", "4.0")
        gi.require_foreign("cairo")
        from gi.repository import Gdk, GLib, Gtk
    except (ImportError, ValueError, OSError) as exc:
        raise GtkUnavailable(
            "GTK Sandbox requires GTK 4, PyGObject and its Cairo bindings. "
            "See the GTK 4 Sandbox section in README.md for installation."
        ) from exc
    if not Gtk.init_check() or Gdk.Display.get_default() is None:
        raise GtkUnavailable("GTK Sandbox could not open a graphical display.")

    app = Gtk.Application()
    app.connect("activate", _activate, Gtk, GLib)
    return app.run([])


def _activate(app, gtk, glib):
    window = app.get_active_window()
    if window is None:
        window = SandboxWindow(app, gtk, glib).window
    window.present()


class SandboxWindow:
    def __init__(self, app, gtk, glib):
        self.gtk = gtk
        self.glib = glib
        self.game = GameState()
        self.sim = self.game.simulation
        self.window = gtk.ApplicationWindow(application=app, title="LtATC — Sandbox")
        self.window.set_default_size(1050, 680)

        layout = gtk.Box(
            orientation=gtk.Orientation.VERTICAL,
            spacing=8,
            margin_top=10,
            margin_bottom=10,
            margin_start=10,
            margin_end=10,
        )
        self.window.set_child(layout)
        toolbar = gtk.Box(spacing=6)
        layout.append(toolbar)
        self.scenarios = gtk.DropDown.new_from_strings(
            ["Free Sandbox", *(preset.title for preset in PRESETS.values())]
        )
        self.scenarios.connect("notify::selected", lambda *_: self.restart())
        toolbar.append(self.scenarios)
        self.pause = self.button(toolbar, gtk, "Resume", self.toggle_pause)
        self.button(toolbar, gtk, "Restart", self.restart)
        self.spawn = self.button(toolbar, gtk, "Add aircraft", self.add_aircraft)
        self.emergency = self.button(
            toolbar, gtk, "Trigger emergency", self.trigger_emergency
        )
        toolbar.append(gtk.Label(label="Traffic rate"))
        self.rates = ("Manual", "Low", "Medium", "High")
        self.rate = gtk.DropDown.new_from_strings(self.rates)
        self.rate.connect("notify::selected", self.change_rate)
        toolbar.append(self.rate)

        body = gtk.Box(spacing=10)
        layout.append(body)
        self.radar = gtk.DrawingArea(hexpand=True, vexpand=True)
        self.radar.set_content_width(440)
        self.radar.set_content_height(340)
        self.radar.set_draw_func(self.draw_radar)
        click = gtk.GestureClick(button=1)
        click.connect("pressed", self.select_on_radar)
        self.radar.add_controller(click)
        body.append(self.radar)

        sidebar = gtk.Box(orientation=gtk.Orientation.VERTICAL, spacing=8)
        sidebar.set_size_request(305, -1)
        body.append(sidebar)
        sidebar.append(gtk.Label(label="Traffic strips", xalign=0))
        self.traffic = gtk.ListBox()
        self.traffic.connect("row-selected", self.select_from_strip)
        traffic_scroll = gtk.ScrolledWindow(vexpand=True, min_content_height=130)
        traffic_scroll.set_policy(gtk.PolicyType.NEVER, gtk.PolicyType.AUTOMATIC)
        traffic_scroll.set_child(self.traffic)
        sidebar.append(traffic_scroll)
        self.rows = {}
        self.syncing_traffic = False

        self.clearances = gtk.Box(orientation=gtk.Orientation.VERTICAL, spacing=6)
        sidebar.append(self.clearances)
        self.clearances.append(gtk.Label(label="Clearances", xalign=0))
        grid = gtk.Grid(column_spacing=6, row_spacing=6, column_homogeneous=True)
        self.clearances.append(grid)
        for cell, (label, kind) in enumerate(
            (
                ("Takeoff", ClearanceType.TAKEOFF),
                ("Land", ClearanceType.LAND),
                ("Go around", ClearanceType.GO_AROUND),
                ("Hold", ClearanceType.HOLD),
                ("Line up", ClearanceType.LINE_UP_AND_WAIT),
                ("Approach", ClearanceType.APPROACH),
            )
        ):
            button = gtk.Button(label=label)
            button.connect("clicked", lambda _, action=kind: self.transmit(action))
            grid.attach(button, cell % 3, cell // 3, 1, 1)

        for label, kind, lower, upper, step, initial in (
            ("Heading (°)", ClearanceType.HEADING, 0, 359, 1, 270),
            ("Altitude (ft)", ClearanceType.ALTITUDE, 0, 10000, 100, 3000),
            ("Speed (kt)", ClearanceType.SPEED, 30, 250, 1, 90),
        ):
            row = gtk.Box(spacing=6)
            self.clearances.append(row)
            row.append(gtk.Label(label=label, xalign=0, hexpand=True))
            value = gtk.SpinButton.new_with_range(lower, upper, step)
            value.set_value(initial)
            row.append(value)
            send = self.button(
                row,
                gtk,
                label.split()[0],
                lambda action=kind, field=value: self.transmit(action, field),
            )
            value.connect("activate", lambda _, button=send: button.emit("clicked"))
        self.runway = gtk.Label(xalign=0)
        sidebar.append(self.runway)
        self.status = gtk.Label(xalign=0, wrap=True, selectable=True)
        layout.append(self.status)
        self.conflicts = gtk.Label(xalign=0, wrap=True)
        layout.append(self.conflicts)

        self.restart()
        self.tick_source = glib.timeout_add(50, self.tick)
        self.window.connect("close-request", self.close)

    @staticmethod
    def button(parent, gtk, label, callback):
        button = gtk.Button(label=label)
        button.connect("clicked", lambda _: callback())
        parent.append(button)
        return button

    def restart(self):
        preset = (None, *PRESETS)[self.scenarios.get_selected()]
        self.game.start_sandbox(restart=True, preset_id=preset)
        self.sim.pause()
        self.last_tick = monotonic()
        self.message = (
            PRESETS[preset].briefing
            if preset
            else "Select an aircraft on the radar or in the traffic list."
        )
        self.game.sandbox.messages.clear()
        self.rate.set_selected(0)
        self.refresh()

    def close(self, _window):
        self.glib.source_remove(self.tick_source)
        return False

    def tick(self):
        now = monotonic()
        dt = min(now - self.last_tick, 0.2)
        self.last_tick = now
        if not self.window.is_active():
            self.sim.pause()
        self.sim.update(dt)
        sandbox = self.game.sandbox
        sandbox.update(dt)
        if sandbox.messages:
            self.message = " ".join(sandbox.messages)
            sandbox.messages.clear()
        self.refresh()
        return True

    def toggle_pause(self):
        if self.sim.paused:
            self.last_tick = monotonic()
            self.sim.resume()
        else:
            self.sim.pause()
        self.refresh()

    def change_rate(self, *_):
        self.game.sandbox.traffic_rate = self.rates[self.rate.get_selected()]

    def add_aircraft(self):
        if self.game.sandbox.spawn() is None:
            self.message = "Aircraft limit reached."
        self.refresh()

    def trigger_emergency(self):
        sandbox = self.game.sandbox
        if sandbox.trigger_emergency():
            self.message = " ".join(sandbox.messages)
            sandbox.messages.clear()
        else:
            self.message = (
                "Emergency unavailable. Check active traffic and runway status."
            )
        self.refresh()

    def transmit(self, kind, field=None):
        if field is not None:
            field.update()
        value = field.get_value_as_int() if field is not None else None
        callsign = self.sim.selected_callsign
        metrics = self.sim.metrics
        result = self.game.sandbox.transmit(callsign, Clearance(kind, value))
        self.message = result.message
        if result.safe:
            label = kind.name.replace("_", " ").lower()
            self.message = f"{callsign}: Roger, {label}" + (
                f" {value}." if value is not None else "."
            )
            if metrics.unsafe_clearances_prevented > metrics.self_corrections:
                metrics.self_corrections += 1
        self.refresh()

    def select_on_radar(self, _gesture, _count, x, y):
        sx = self.radar.get_width() / RADAR_WIDTH
        sy = self.radar.get_height() / RADAR_HEIGHT
        candidates = [
            (hypot(x - plane.x * sx, y - plane.y * sy), plane.callsign)
            for plane in self.sim.aircraft.values()
        ]
        distance, callsign = min(candidates, default=(float("inf"), None))
        self.sim.select(callsign if distance <= 22 else None)
        self.refresh()

    def select_from_strip(self, _list, row):
        if not self.syncing_traffic:
            self.sim.select(row.callsign if row else None)
            self.refresh()

    def update_strips(self):
        self.syncing_traffic = True
        for callsign in tuple(self.rows):
            if callsign not in self.sim.aircraft:
                self.traffic.remove(self.rows.pop(callsign))
        for callsign, plane in self.sim.aircraft.items():
            row = self.rows.get(callsign)
            if row is None:
                row = self.gtk.ListBoxRow()
                row.callsign = callsign
                row.set_child(
                    self.gtk.Label(
                        xalign=0,
                        margin_top=4,
                        margin_bottom=4,
                        margin_start=6,
                        margin_end=6,
                    )
                )
                self.rows[callsign] = row
                self.traffic.append(row)
            text = (
                f"{callsign}{' • PRIORITY' if plane.emergency else ''} → {plane.destination}\n"
                f"{plane.state.name.replace('_', ' ').title()}\n"
                f"Assigned  {plane.target_altitude} ft  {plane.target_heading:03.0f}°  "
                f"{plane.target_speed} kt"
            )
            label = row.get_child()
            if label.get_text() != text:
                label.set_text(text)
        selected = self.rows.get(self.sim.selected_callsign)
        if selected != self.traffic.get_selected_row():
            self.traffic.select_row(selected)
        self.syncing_traffic = False

    def refresh(self):
        sandbox = self.game.sandbox
        running = not (self.sim.game_over or self.sim.session_finished)
        self.pause.set_label("Resume" if self.sim.paused else "Pause")
        self.pause.set_sensitive(running)
        self.clearances.set_sensitive(
            running and self.sim.selected_callsign is not None
        )
        self.spawn.set_sensitive(running and not sandbox.challenge_active)
        self.rate.set_sensitive(running and sandbox.preset is None)
        self.emergency.set_sensitive(running and sandbox.preset is None)
        runway = self.sim.runway
        runway_status = "Closed" if runway.closed else runway.occupied_by or "Clear"
        self.runway.set_text(f"Runway {runway.name} · {runway_status}")
        if sandbox.challenge_finished:
            status = sandbox.challenge_report
        elif self.sim.game_over:
            status = f"Collision · {self.sim.collision.reason}"
        else:
            status = self.message
        self.status.set_text(status)
        conflicts = self.sim.safety.conflicts(list(self.sim.aircraft.values()))
        warning = ""
        if conflicts and running:
            pair = next((item for item in conflicts if item.critical), conflicts[0])
            severity = "Critical separation" if pair.critical else "Separation warning"
            warning = f"{severity} · {pair.first} / {pair.second}"
        self.conflicts.set_text(warning)
        self.conflicts.set_visible(bool(warning))
        self.update_strips()
        self.radar.queue_draw()

    def draw_radar(self, _area, cr, width, height):
        cr.scale(width / RADAR_WIDTH, height / RADAR_HEIGHT)
        cr.set_source_rgb(0.063, 0.118, 0.137)
        cr.paint()
        cr.set_line_width(1)
        cr.set_source_rgb(0.16, 0.29, 0.29)
        for radius in (80, 160, 240):
            cr.arc(350, 295, radius, 0, tau)
            cr.stroke()

        cr.set_source_rgb(0.44, 0.85, 0.85)
        cr.set_font_size(13)
        for label, x1, y1, x2, y2, tx, ty in GATES:
            cr.move_to(x1, y1)
            cr.line_to(x2, y2)
            cr.stroke()
            cr.move_to(tx, ty)
            cr.show_text(label)

        runway = self.sim.runway
        runway_color = (0.94, 0.57, 0.24) if runway.closed else (0.79, 0.82, 0.80)
        cr.set_source_rgb(*runway_color)
        cr.set_line_width(9)
        cr.move_to(runway.start_x, runway.start_y)
        cr.line_to(runway.end_x, runway.end_y)
        cr.stroke()
        cr.move_to(min(runway.start_x, runway.end_x), runway.end_y + 22)
        cr.show_text(f"RWY {runway.name}" + (" CLOSED" if runway.closed else ""))

        cr.set_line_width(2)
        cr.select_font_face("monospace")
        for plane in self.sim.aircraft.values():
            x, y = plane.x, plane.y
            trail = self.sim.trails.get(plane.callsign)
            if trail:
                cr.set_source_rgb(0.26, 0.46, 0.40)
                cr.move_to(*trail[0])
                for point in trail:
                    cr.line_to(*point)
                cr.stroke()
            if plane.selected:
                cr.set_source_rgb(1, 0.95, 0.64)
                cr.arc(x, y, 12, 0, tau)
                cr.stroke()
                if plane.altitude > 0:
                    cr.set_dash([4, 3])
                    cr.move_to(x, y)
                    cr.line_to(*plane.predicted_position(8))
                    cr.stroke()
                    cr.set_dash([])
            color = (1, 0.35, 0.38) if plane.emergency else (0.51, 0.91, 0.79)
            cr.set_source_rgb(*color)
            cr.arc(x, y, 5, 0, tau)
            cr.fill()
            label = f"{plane.callsign}  {plane.altitude} ft  {plane.heading:03.0f}°"
            label_width = cr.text_extents(label).width
            cr.move_to(
                max(4, min(x + 12, RADAR_WIDTH - label_width - 4)), max(14, y - 12)
            )
            cr.show_text(label)
