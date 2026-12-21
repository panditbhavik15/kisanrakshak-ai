"""Deterministic field-state updater.

Update rules are deterministic and illustrative. No field calibration has been
performed.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime
from typing import Any, Optional

from .state import FieldState


class FieldStateUpdater:
    def __init__(self, weather_window_size: int = 5):
        if weather_window_size <= 0:
            raise ValueError("weather_window_size must be positive")
        self.weather_window_size = int(weather_window_size)
        self.last_skipped: list[str] = []

    def _observed_at(self, rec: Any) -> str:
        if isinstance(rec, dict):
            return str(rec.get("observed_at", ""))
        return str(getattr(rec, "observed_at", ""))

    def _to_dict(self, rec: Any) -> dict:
        if isinstance(rec, dict):
            return dict(rec)
        if hasattr(rec, "model_dump"):
            return rec.model_dump()
        if hasattr(rec, "dict"):
            return rec.dict()
        return {"value": rec}

    def update(self, current_state: FieldState, new_records: Any) -> FieldState:
        self.last_skipped = []
        nr = new_records if isinstance(new_records, dict) else {}
        # support nested "records"
        if "records" in nr and isinstance(nr["records"], dict):
            nr = {**nr["records"], **{k: v for k, v in nr.items() if k != "records"}}

        weather_rec = nr.get("weather", nr.get("weather_record"))
        crop_stage_rec = nr.get("crop_stage", nr.get("crop_stage_record"))
        risk_rec = nr.get("risk_assessment", nr.get("assessment"))

        if weather_rec is None:
            self.last_skipped.append("weather")
        if crop_stage_rec is None:
            self.last_skipped.append("crop_stage")
        if risk_rec is None:
            self.last_skipped.append("risk_assessment")

        # new state (deep copy)
        new_state = FieldState(
            field_id=current_state.field_id,
            geo=current_state.geo,
            crop=current_state.crop,
            crop_stage=current_state.crop_stage,
            state_timestamp=current_state.state_timestamp,
            weather_window=[self._to_dict(r) if not isinstance(r, dict) else dict(r)
                           for r in (current_state.weather_window or [])],
            disease_pressure=dict(current_state.disease_pressure or {}),
            soil_moisture_proxy=current_state.soil_moisture_proxy,
            last_risk_assessment_id=current_state.last_risk_assessment_id,
            source=current_state.source,
        )

        # weather window
        if weather_rec is not None:
            wdict = self._to_dict(weather_rec)
            window = list(new_state.weather_window) + [wdict]
            window.sort(key=lambda r: self._observed_at(r))
            new_state.weather_window = window[-self.weather_window_size:]
            # soil moisture proxy (illustrative)
            hum = wdict.get("humidity_pct")
            if hum is not None:
                new_state.soil_moisture_proxy = float(hum) / 100.0
            new_state.state_timestamp = self._observed_at(wdict) or new_state.state_timestamp

        # crop stage
        if crop_stage_rec is not None:
            cd = self._to_dict(crop_stage_rec)
            if "stage" in cd:
                new_state.crop_stage = cd["stage"]
            if "crop" in cd:
                new_state.crop = cd["crop"]

        # disease pressure EMA driven by risk assessment
        if risk_rec is not None:
            rd = self._to_dict(risk_rec)
            aid = rd.get("assessment_id")
            if aid is not None:
                new_state.last_risk_assessment_id = str(aid)
            risk_score = rd.get("risk_score")
            if risk_score is not None:
                # disease name from outbreak record if present
                disease = "default"
                outbreak = nr.get("outbreak")
                if outbreak is not None:
                    od = self._to_dict(outbreak)
                    disease = od.get("disease_or_pest", disease)
                alpha = 0.3
                old = new_state.disease_pressure.get(disease, 0.0)
                new_state.disease_pressure[disease] = (alpha * float(risk_score)
                                                     + (1 - alpha) * old)

        return new_state
