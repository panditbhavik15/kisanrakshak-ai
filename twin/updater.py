"""Deterministic field-state updater.

Update rules are deterministic and illustrative. No field calibration has been
performed.
"""

import os
from datetime import datetime, timezone

from .state import FieldState
from .causal_graph import CausalGraph
from . import load_config


class FieldStateUpdater:
    def __init__(self, config_path: str = "twin/config.yaml"):
        self.config = load_config(config_path)
        self.weather_window_size = int(self.config.get("weather_window_size", 10))
        self.pressure_decay = float(self.config.get("pressure_decay_per_step", 0.95))
        self.pressure_ceiling = float(self.config.get("pressure_ceiling", 1.0))
        rules_path = self.config.get("rules_path", "twin/rules.yaml")
        # resolve relative to repo root if needed
        if not os.path.exists(rules_path):
            alt = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), rules_path)
            if os.path.exists(alt):
                rules_path = alt
        self.graph = CausalGraph(rules_path)

    def _is_weather(self, record: dict) -> bool:
        return isinstance(record, dict) and ("temperature_c" in record or "humidity_pct" in record or "observed_at" in record)

    def _is_crop_stage(self, record: dict) -> bool:
        return isinstance(record, dict) and "stage" in record and "sowing_date" in record

    def _active_conditions(self, state: FieldState) -> set:
        conds = set()
        # latest weather
        if state.weather_window:
            latest = state.weather_window[-1]
            hum = latest.get("humidity_pct")
            if hum is not None and float(hum) >= 70:
                conds.add("high_humidity")
            temp = latest.get("temperature_c")
            if temp is not None and float(temp) >= 25:
                conds.add("warm_temp")
            lw = latest.get("leaf_wetness_min")
            if lw is not None and float(lw) > 0:
                conds.add("leaf_wetness")
            # humidity high implies wetness proxy
            if hum is not None and float(hum) >= 80:
                conds.add("leaf_wetness")
        stage = state.crop_stage
        if stage in ("flowering", "fruiting"):
            conds.add("susceptible_stage")
        return conds

    def update(self, state: FieldState, record) -> FieldState:
        if not isinstance(record, dict) or not record:
            return state  # skip missing

        # decay pressure
        new_pressure = state.disease_pressure * self.pressure_decay

        new_state = FieldState(
            field_id=state.field_id,
            crop=state.crop,
            crop_stage=state.crop_stage,
            geo=state.geo,
            weather_window=list(state.weather_window),
            disease_pressure=new_pressure,
            soil_proxy=state.soil_proxy,
            last_updated=state.last_updated,
            source=state.source,
        )

        if self._is_weather(record):
            # update weather window
            new_state.weather_window.append(record)
            if len(new_state.weather_window) > self.weather_window_size:
                new_state.weather_window = new_state.weather_window[-self.weather_window_size:]
            # recompute pressure
            conds = self._active_conditions(new_state)
            effects = self.graph.effect_for(conds)
            add = 0.0
            for eff, w, src in effects:
                if "pressure" in eff:
                    add += w
            new_state.disease_pressure = min(self.pressure_ceiling, new_state.disease_pressure + add)
            new_state.last_updated = record.get("observed_at", new_state.last_updated) or new_state.last_updated
            if not new_state.last_updated:
                new_state.last_updated = datetime.now(timezone.utc).isoformat()
        elif self._is_crop_stage(record):
            new_state.crop_stage = record.get("stage", new_state.crop_stage)
            new_state.crop = record.get("crop", new_state.crop)
            conds = self._active_conditions(new_state)
            effects = self.graph.effect_for(conds)
            add = 0.0
            for eff, w, src in effects:
                if "pressure" in eff:
                    add += w
            new_state.disease_pressure = min(self.pressure_ceiling, new_state.disease_pressure + add)
            new_state.last_updated = datetime.now(timezone.utc).isoformat()
        else:
            # unknown record type: skip, but decay already applied? 
            # Per spec, missing/skipped returns unchanged. Revert decay.
            return state

        return new_state
