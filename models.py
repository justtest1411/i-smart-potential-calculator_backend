# """NumPy model calculations. Inputs are validated in schemas.py first."""

from __future__ import annotations

import numpy as np


class CalculationError(ValueError):
    """Raised if otherwise valid inputs cannot produce finite model outputs."""


def calculate(inputs: dict) -> dict:
    """Return time-series estimates using the equations specified for this model.

    This is a scalar, preliminary model, not an experimentally validated or
    spatial/vector electromagnetic simulation.
    """
    # Convert the units shown by the frontend to SI units.
    frequency_hz = inputs["frequency_mhz"] * 1_000_000.0
    intensity_w_m2 = inputs["intensity_mw_cm2"] * 10.0
    magnetic_field_t = inputs["magnetic_field_mt"] * 1e-3
    density = inputs["density_kg_m3"]
    sound_speed = inputs["speed_of_sound_m_s"]
    conductivity = inputs["conductivity_s_m"]

    time = np.linspace(
        inputs["time_start_s"], inputs["time_end_s"], inputs["sample_count"]
    )
    phase = 2.0 * np.pi * frequency_hz * time

    # Supplied preliminary equations: pressure in Pa and particle velocity in m/s.
    pressure = np.sqrt(2.0 * intensity_w_m2 * density * sound_speed) * np.cos(phase)
    velocity = np.sqrt(2.0 * intensity_w_m2 / (density * sound_speed)) * np.cos(phase)

    # Scalar simplified estimate; vector geometry assumes perpendicular velocity/magnetic-field orientation.
    current_density = conductivity * magnetic_field_t * velocity

    arrays = (time, pressure, velocity, current_density)
    if not all(np.all(np.isfinite(array)) for array in arrays):
        raise CalculationError("Inputs produced non-finite results; check their magnitudes.")

    return {
        "time": time.tolist(),
        "pressure": pressure.tolist(),
        "velocity": velocity.tolist(),
        "current_density": current_density.tolist(),
        "input_parameters": {
            key: inputs[key]
            for key in (
                "tissue_type", "conductivity_s_m", "density_kg_m3",
                "speed_of_sound_m_s", "frequency_mhz", "intensity_mw_cm2",
                "magnetic_field_mt", "time_start_s", "time_end_s", "sample_count",
            )
        },
        "units": {
            "inputs": {
                "frequency_mhz": "MHz", "intensity_mw_cm2": "mW/cm^2",
                "magnetic_field_mt": "mT", "conductivity_s_m": "S/m",
                "density_kg_m3": "kg/m^3", "speed_of_sound_m_s": "m/s",
                "time_start_s": "s", "time_end_s": "s", "sample_count": "samples",
            },
            "outputs": {
                "time": "s", "pressure": "Pa", "velocity": "m/s",
                "current_density": "A/m^2",
            },
        },
        "calculation_assumptions": [
            "Equations are preliminary simplified estimates, not experimentally validated predictions.",
            "The scalar J = sigma*B*v relation does not calculate vector directions and assumes full coupling/alignment.",
            "Velocity and magnetic-field vectors are assumed to be perpendicular.",
            "Acoustic particle velocity is not treated as actual ion drift velocity.",
            "The model uses uniform, constant tissue properties and field magnitudes over the time interval.",
        ],
        "model_limitations": [
            "Electric field (V/m) is not electric potential (V); spatial potential needs a spatial model and boundary conditions.",
            "Pulse repetition frequency, pulse width, duty cycle, and exposure-time gating are not implemented. The sinusoidal carrier is not a pulsed-LIPUS exposure model.",
            "Predefined tissue properties are supplied by the frontend and are not duplicated or stored in the backend.",
            "Spatial variation, tissue interfaces, and full vector electromagnetic effects are not represented.",
        ],
    }
