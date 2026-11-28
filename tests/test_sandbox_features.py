# SPDX-License-Identifier: GPL-3.0-or-later

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tk_test_support import create_test_root

from game.aircraft import AircraftState
from game.game_state import GameState
from game.clearances import Clearance, ClearanceType as C
from sandbox.persistence import load_scenario, save_scenario
from ui.main_window import MainWindow


class SandboxFeatureTests(unittest.TestCase):
    def setUp(self):
        self.game = GameState()
        self.game.start_sandbox()

    def test_priority_landing_and_closure_expire_only_when_running(self):
        manager = self.game.sandbox
        self.assertTrue(manager.trigger_emergency())
        plane = self.game.simulation.get_aircraft("ACADEMY 02")
        self.assertTrue(plane.emergency)
        plane.state, plane.altitude = AircraftState.PARKED, 0
        manager.update(.1)
        self.assertFalse(plane.emergency)
        self.assertTrue(manager.trigger_emergency())
        self.assertTrue(self.game.simulation.runway.closed)
        self.game.simulation.pause()
        for _ in range(200):
            manager.update(.1)
        self.assertTrue(self.game.simulation.runway.closed)
        self.game.simulation.resume()
        for _ in range(151):
            manager.update(.1)
        self.assertFalse(self.game.simulation.runway.closed)

    def test_challenge_escalates_counts_exits_and_finishes(self):
        manager = self.game.sandbox
        manager.start_challenge()
        self.game.simulation.get_aircraft("ACADEMY 02").x = 740
        manager.update(.1)
        self.assertEqual(manager.challenge_handled, 1)
        manager.challenge_elapsed = 59.9
        manager.update(.2)
        self.assertEqual(manager.traffic_rate, "Medium")
        manager.challenge_elapsed = 119.9
        manager.update(.2)
        self.assertEqual(manager.traffic_rate, "High")
        manager.challenge_elapsed = 179.9
        manager.update(.2)
        self.assertTrue(manager.challenge_finished)
        self.assertTrue(self.game.simulation.paused)
        self.assertIn("Score:", manager.challenge_report)
        self.game.simulation.resume()
        self.assertTrue(self.game.simulation.paused)
        self.assertIsNone(manager.spawn())
        self.assertFalse(self.game.simulation.transmit("ACADEMY 02", Clearance(C.HEADING, 90)).safe)

    def test_assignment_scoring_requires_the_correct_gate(self):
        manager = self.game.sandbox
        manager.start_challenge()
        plane = self.game.simulation.get_aircraft("ACADEMY 02")
        plane.destination = "NORTH"
        plane.x, plane.y = 740, 295
        manager.update(.1)
        self.assertEqual(manager.challenge_handled, 0)
        self.assertEqual(manager.challenge_missed, 1)
        self.assertNotIn(plane.callsign, self.game.simulation.aircraft)
        self.assertIn("Destination missed", manager.messages[-1])

    def test_fixed_scenarios_can_be_completed_and_restarted(self):
        sim = self.game.simulation
        for preset, first, second in (
                ("busy_runway", "ARRIVAL 08", "CARGO 80"),
                ("priority_arrival", "MEDIC 81", "ARRIVAL 09")):
            with self.subTest(preset=preset):
                self.game.start_sandbox(preset_id=preset)
                manager = self.game.sandbox
                starting_traffic = list(sim.aircraft.values())
                self.assertEqual(starting_traffic, list(manager.preset.starting_traffic()))
                self.assertTrue(sim.paused)
                self.assertIsNone(manager.spawn())
                self.assertFalse(manager.trigger_emergency())
                sim.resume()
                self.assertTrue(manager.transmit(first, Clearance(C.APPROACH)).safe)
                self.assertTrue(manager.transmit(first, Clearance(C.LAND)).safe)
                for _ in range(50):
                    sim.update(.2)
                    manager.update(.2)
                if preset == "busy_runway":
                    self.assertTrue(manager.transmit(second, Clearance(C.TAKEOFF)).safe)
                else:
                    self.assertTrue(manager.transmit(second, Clearance(C.APPROACH)).safe)
                    self.assertTrue(manager.transmit(second, Clearance(C.LAND)).safe)
                for _ in range(150):
                    sim.update(.2)
                    manager.update(.2)
                self.assertTrue(manager.challenge_finished)
                self.assertIn("Objective complete", manager.challenge_report)
                self.assertEqual(manager.challenge_handled, 2)
                if preset == "priority_arrival":
                    self.assertTrue(any("MEDIC 81: Priority landing complete" in event
                                        for event in manager.timeline))
                self.game.start_sandbox(preset_id=preset)
                self.assertEqual(list(sim.aircraft.values()), list(manager.preset.starting_traffic()))
                self.assertEqual(self.game.sandbox.timeline, [])

    def test_debrief_records_clearances_and_separation_warning_episodes(self):
        self.game.start_sandbox(preset_id="priority_arrival")
        sim = self.game.simulation
        manager = self.game.sandbox
        self.assertFalse(manager.transmit("MEDIC 81", Clearance(C.GO_AROUND)).safe)
        self.assertTrue(manager.transmit("MEDIC 81", Clearance(C.APPROACH)).safe)
        self.assertTrue(manager.transmit("MEDIC 81", Clearance(C.GO_AROUND)).safe)
        priority = sim.aircraft["MEDIC 81"]
        arrival = sim.aircraft["ARRIVAL 09"]
        arrival.x = priority.x + 60
        arrival.altitude = arrival.target_altitude = 2000
        manager.update(.2)
        manager.update(.2)
        self.assertEqual(len(manager.timeline), 2)
        self.assertIn("00:00  MEDIC 81: Go-around issued.", manager.timeline)
        self.assertIn("00:00  ARRIVAL 09 / MEDIC 81: Separation warning.", manager.timeline)
        sim.resume()
        arrival.x = 740
        manager.update(.2)
        self.assertIn("00:00  ARRIVAL 09: Destination missed (LAND).", manager.timeline)

    def test_all_exit_gates_and_landing_assignment(self):
        manager = self.game.sandbox
        plane = self.game.simulation.get_aircraft("ACADEMY 02")
        for destination, x, y in (("NORTH", 350, -31), ("SOUTH", 350, 621),
                                   ("WEST", -31, 295), ("EAST", 731, 295)):
            plane.destination, plane.x, plane.y = destination, x, y
            self.assertTrue(manager.reached_destination(plane))
            if destination in ("NORTH", "SOUTH"):
                plane.x = 431
            else:
                plane.y = 376
            self.assertFalse(manager.reached_destination(plane))
        manager.start_challenge()
        plane.destination = "LAND"
        plane.x, plane.y = 350, 295
        plane.state, plane.altitude = AircraftState.PARKED, 0
        manager.update(.1)
        self.assertEqual(manager.challenge_handled, 1)
        manager.update(.1)
        self.assertEqual(manager.challenge_handled, 1)

    def test_destination_persistence_and_legacy_scenarios(self):
        plane = self.game.simulation.get_aircraft("ACADEMY 02")
        plane.destination = "WEST"
        with TemporaryDirectory() as folder:
            path = Path(folder) / "scenario.json"
            save_scenario(path, self.game.sandbox)
            self.assertEqual(load_scenario(path).simulation.get_aircraft(plane.callsign).destination, "WEST")
            data = json.loads(path.read_text())
            data["aircraft"][0]["destination"] = "UNKNOWN"
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                load_scenario(path)
            del data["aircraft"][0]["destination"]
            path.write_text(json.dumps(data))
            self.assertIn(load_scenario(path).simulation.get_aircraft(plane.callsign).destination,
                          ("LAND", "NORTH", "EAST", "SOUTH", "WEST"))

    def test_automatic_emergencies_and_bounded_trails(self):
        manager = self.game.sandbox
        manager.emergencies = True
        for _ in range(151):
            manager.update(.2)
        self.assertTrue(self.game.simulation.get_aircraft("ACADEMY 02").emergency)
        for _ in range(100):
            self.game.simulation.update(.2)
        self.assertEqual(len(self.game.simulation.trails["ACADEMY 02"]), 20)
        self.game.simulation.remove_aircraft("ACADEMY 02")
        self.assertNotIn("ACADEMY 02", self.game.simulation.trails)

    def test_round_trip_and_bad_load_preserve_session(self):
        sim = self.game.simulation
        sim.select("ACADEMY 02")
        sim.set_speed(2)
        self.game.sandbox.traffic_rate = "High"
        self.game.sandbox.trigger_emergency()
        self.game.sandbox.trigger_emergency()
        with TemporaryDirectory() as folder:
            path = Path(folder) / "scenario.json"
            save_scenario(path, self.game.sandbox)
            loaded = load_scenario(path)
            self.assertTrue(loaded.simulation.paused)
            self.assertEqual(loaded.simulation.speed, 2)
            self.assertEqual(loaded.simulation.selected_callsign, "ACADEMY 02")
            self.assertTrue(loaded.simulation.runway.closed)
            self.assertEqual(loaded._closure_remaining, 15)
            self.game.load_sandbox(path)
            self.assertIs(self.game.simulation, sim)
            original = path.read_text()
            for corrupt in ("[]", "{}", original.replace('"altitude": 3000', '"altitude": 3.5'),
                            original.replace('"speed": 90', '"speed": NaN')):
                path.write_text(corrupt)
                with self.assertRaises(ValueError):
                    self.game.load_sandbox(path)
                self.assertEqual(sim.selected_callsign, "ACADEMY 02")
                self.assertEqual(len(sim.aircraft), 1)


class FeatureSmokeTests(unittest.TestCase):
    def test_preset_menu_and_debrief_retry(self):
        root = create_test_root()
        try:
            with patch("ui.main_window.default_progress_path", return_value=None):
                window = MainWindow(root)
            menu_bar = root.nametowidget(root.cget("menu"))
            sandbox_menu = next(menu_bar.nametowidget(menu_bar.entrycget(index, "menu"))
                                for index in range(menu_bar.index("end") + 1)
                                if menu_bar.type(index) == "cascade"
                                and menu_bar.entrycget(index, "label") == "Sandbox")
            sandbox_menu.invoke("Busy Runway")
            self.assertEqual(window.lesson_panel.title_label.cget("text"), "Busy Runway")
            starting_traffic = list(window.sandbox.preset.starting_traffic())
            sim = window.simulation
            sim.get_aircraft("ARRIVAL 08").x = 740
            sim.resume()
            window.sandbox.update(.2)
            window.sandbox.finish_challenge()
            debrief_contents = []

            def retry_from_debrief():
                dialog = next(widget for widget in root.winfo_children()
                              if widget.winfo_class() == "Toplevel")
                try:
                    widgets = list(self.descendants(dialog))
                    timeline = next(widget for widget in widgets if widget.winfo_class() == "Text")
                    debrief_contents.append(timeline.get("1.0", "end"))
                    retry = next(widget for widget in widgets if widget.winfo_class() == "Button"
                                 and widget.cget("text") == "Retry scenario")
                    retry.invoke()
                finally:
                    if dialog.winfo_exists():
                        dialog.destroy()

            root.after_idle(retry_from_debrief)
            sandbox_menu.invoke("View shift debrief")
            self.assertIn("00:00  ARRIVAL 08: Destination missed", debrief_contents[0])
            self.assertEqual(list(sim.aircraft.values()), starting_traffic)
            self.assertTrue(sim.paused)
        finally:
            root.destroy()

    def test_lesson_four_radar_and_save_load_menu(self):
        root = create_test_root()
        try:
            with patch("ui.main_window.default_progress_path", return_value=None):
                window = MainWindow(root)
            window._cancel_startup()
            window.show_lesson_menu()
            root.update()
            buttons = [child for child in self.descendants(window.frame)
                       if child.winfo_class() == "Button" and child.cget("text").startswith("Lesson 4")]
            self.assertEqual(len(buttons), 1)
            buttons[0].invoke()
            self.assertEqual(window.lessons.current.lesson_id, "04")
            window.select_aircraft("ARRIVAL 04")
            for kind in (C.APPROACH, C.GO_AROUND, C.APPROACH):
                window.issue_clearance(Clearance(kind))
            window.check_runway()
            window.issue_clearance(Clearance(C.LAND))
            for _ in range(100):
                window.simulation.update(.1)
                window.lessons.current.update(window.simulation)
            self.assertTrue(window.lessons.current.completed)
            window.start_sandbox()
            window.select_aircraft("ACADEMY 02")
            window.simulation.update(.2)
            window.simulation.update(.2)
            window.simulation.update(.2)
            window.refresh()
            self.assertTrue(window.radar.find_withtag("exit_gate"))
            self.assertIn("DEST EAST", window.aircraft_panel.label.cget("text"))
            self.assertTrue(window.radar.find_withtag("plane_marker"))
            sprite = window.radar.plane_sprite
            self.assertIsNot(sprite.at_heading(0), sprite.at_heading(90))
            self.assertLessEqual(sprite.size, 48)
            self.assertEqual(set(window.aircraft_panel.strips), set(window.simulation.aircraft))
            strip = window.aircraft_panel.strips["ACADEMY 02"]
            self.assertIn("EAST", strip.cget("text"))
            window.select_aircraft(None)
            strip.invoke()
            self.assertEqual(window.simulation.selected_callsign, "ACADEMY 02")
            self.assertEqual(strip.cget("relief"), "sunken")
            window.simulation.aircraft["ACADEMY 02"].emergency = True
            window.refresh()
            self.assertIn("PRIORITY", strip.cget("text"))
            self.assertTrue(window.radar.find_withtag("trail"))
            self.assertTrue(window.radar.find_withtag("heading_preview"))
            with TemporaryDirectory() as folder:
                path = str(Path(folder) / "scenario.json")
                with patch("ui.main_window.filedialog.asksaveasfilename", return_value=path):
                    window.save_sandbox()
                window.clear_all()
                window.refresh()
                self.assertFalse(window.aircraft_panel.strips)
                with patch("ui.main_window.filedialog.askopenfilename", return_value=path):
                    window.load_sandbox()
                self.assertIn("ACADEMY 02", window.simulation.aircraft)
                self.assertTrue(window.simulation.paused)
                self.assertIs(window.sandbox.simulation, window.simulation)
                window.simulation_menu.invoke(1)
                self.assertFalse(window.simulation.paused)
                window.simulation_menu.invoke(0)
                self.assertTrue(window.simulation.paused)
            for mode in ("teletext", "dos", "radar"):
                window._set_display_mode(mode)
                window.refresh()
                root.update_idletasks()
            window.start_challenge()
            self.assertTrue(window.sandbox.challenge_active)
            window.clear_all()
            self.assertEqual(len(window.simulation.aircraft), 1)
            self.assertEqual(len(root.tk.call("after", "info")), 1)
        finally:
            root.destroy()

    def descendants(self, widget):
        for child in widget.winfo_children():
            yield child
            yield from self.descendants(child)
