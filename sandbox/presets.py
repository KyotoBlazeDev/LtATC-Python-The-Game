# SPDX-License-Identifier: GPL-3.0-or-later

from dataclasses import dataclass

from game.aircraft import Aircraft, AircraftState


@dataclass(frozen=True)
class SandboxPreset:
    title: str
    briefing: str
    departures: tuple[str, ...] = ()
    arrivals: tuple[tuple[str, int, int], ...] = ()
    priority: str | None = None

    def starting_traffic(self):
        for callsign in self.departures:
            yield Aircraft(
                callsign,
                445,
                360,
                state=AircraftState.HOLDING_SHORT,
                destination="WEST",
            )
        for callsign, x, altitude in self.arrivals:
            yield Aircraft(
                callsign,
                x,
                360,
                altitude=altitude,
                speed=65,
                target_altitude=altitude,
                target_speed=65,
                state=AircraftState.AIRBORNE,
                emergency=callsign == self.priority,
                destination="LAND",
            )


PRESETS = {
    "busy_runway": SandboxPreset(
        "Busy Runway",
        "Runway 27 serves an arrival and a departure. Land ARRIVAL 08 and "
        "guide CARGO 80 through the west gate. Clear one aircraft at a time "
        "and check that the runway is free before clearing the next.",
        departures=("CARGO 80",),
        arrivals=(("ARRIVAL 08", 610, 1500),),
    ),
    "priority_arrival": SandboxPreset(
        "Priority Arrival",
        "MEDIC 81 has requested priority. Land it before ARRIVAL 09, then "
        "land ARRIVAL 09. Keep the aircraft separated while the runway clears.",
        arrivals=(("MEDIC 81", 540, 1500), ("ARRIVAL 09", 660, 3500)),
        priority="MEDIC 81",
    ),
}
