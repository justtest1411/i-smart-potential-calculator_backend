# i-SMART Potential Calculator – Backend

## Project Overview

This project contains the backend API for an i-SMART-based computational interface.

The backend receives tissue properties, LIPUS parameters, and magnetic field strength from the frontend and performs preliminary time-series calculations.

**Note:** This is a preliminary computational model, not an experimentally validated prediction or a complete electric-potential simulation.

## Technologies Used

- Python
- FastAPI
- NumPy
- Pydantic
- Uvicorn

## Project Structure

```text
backend/
├── main.py
├── models.py
├── schemas.py
├── requirements.txt
└── README.md
```

## Features

- Receives input parameters through REST API.
- Validates input data using Pydantic.
- Converts input units into SI units.
- Generates time-series data.
- Calculates:
  - Acoustic Pressure
  - Particle Velocity
  - Current Density
- Returns calculation results in JSON format.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks backend server status |
| POST | `/calculate` | Performs time-series calculations |

## Input Parameters

### Tissue Properties
- Tissue type
- Density (kg/m³)
- Electrical conductivity (S/m)
- Speed of sound (m/s)

### LIPUS Parameters
- Frequency (MHz)
- Intensity (mW/cm²)

### Magnetic Field
- Magnetic field strength (mT)

## Calculation Equations

Acoustic Pressure:

\[
p(t)=\sqrt{2I\rho c}\cos(2\pi ft)
\]

Particle Velocity:

\[
v(t)=\sqrt{\frac{2I}{\rho c}}\cos(2\pi ft)
\]

Current Density:

\[
J(t)=\sigma Bv(t)
\]

## Running the Backend Locally

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Start the server

```bash
uvicorn main:app --reload
```

### 3. Open Swagger documentation

```text
http://127.0.0.1:8000/docs
```

## Model Assumptions and Limitations

- The calculations are preliminary simplified estimates.
- The scalar current-density equation assumes perpendicular velocity and magnetic-field directions.
- Acoustic particle velocity is not treated as actual ion drift velocity.
- The model does not implement pulse repetition frequency, pulse width, or duty cycle.
- Spatial variation and full vector electromagnetic effects are not represented.
- Electric field and electric potential are not currently calculated by this implementation.

## Future Development

- Frontend and backend integration.
- Visualization of calculated time-series data.
- Further development and validation of the electromagnetic model.
- Development of a spatial electric-potential calculation model.
