from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from models import CalculationError, calculate as calculate_series
from schemas import TimeSeriesCalculationRequest

app = FastAPI(
    title="I-Smart Potential Calculator API",
    description="Calculates preliminary acoustic and electromagnetic field time series.",
    version="1.0.0",
)

# Sampling configuration only; all physical input values come from the request.
TIME_SERIES_CYCLES = 5
SAMPLES_PER_CYCLE = 200

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def request_validation_exception_handler(request, exc):
    errors = []
    for error in exc.errors():
        location = ".".join(str(part) for part in error["loc"] if part != "body")
        errors.append({
            "field": location or "request",
            "message": error["msg"],
        })
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "status": "error",
            "success": False,
            "message": "Invalid or missing input parameters.",
            "errors": errors,
        },
    )


@app.get("/health", tags=["Health"])
def health():
    return {
        "status": "success",
        "success": True,
        "message": "The i-SMART backend server is running.",
    }


@app.post("/calculate", tags=["Calculations"])
def calculate_endpoint(payload: TimeSeriesCalculationRequest):
    try:
        tissue = payload.tissue
        lipus = payload.lipus
        magnetic = payload.magnetic
        frequency = lipus.frequency_mhz
        intensity = lipus.intensity_mw_cm2
        magnetic_field = magnetic.magnetic_field_mt
        frequency_hz = frequency * 1_000_000.0
        intensity_w_m2 = intensity * 10.0
        magnetic_field_t = magnetic_field * 1e-3
        time_start = 0.0
        time_end = TIME_SERIES_CYCLES / frequency_hz
        sample_count = TIME_SERIES_CYCLES * SAMPLES_PER_CYCLE

        series = calculate_series({
            "tissue_type": tissue.tissue_type,
            "conductivity_s_m": tissue.conductivity,
            "density_kg_m3": tissue.density,
            "speed_of_sound_m_s": tissue.speed_of_sound,
            "frequency_mhz": frequency,
            "intensity_mw_cm2": intensity,
            "magnetic_field_mt": magnetic_field,
            "time_start_s": time_start,
            "time_end_s": time_end,
            "sample_count": sample_count,
        })

        return {
            "status": "success",
            "success": True,
            "input_parameters": {
                "tissue": {
                    "tissue_type": tissue.tissue_type,
                    "density": tissue.density,
                    "conductivity": tissue.conductivity,
                    "speed_of_sound": tissue.speed_of_sound,
                },
                "lipus": {
                    "frequency_mhz": frequency,
                    "intensity_mw_cm2": intensity,
                },
                "magnetic": {
                    "magnetic_field_mt": magnetic_field,
                },
                "time_start_s": time_start,
                "time_end_s": time_end,
                "sample_count": sample_count,
            },
            "converted_si_units": {
                "frequency_hz": frequency_hz,
                "intensity_w_m2": intensity_w_m2,
                "magnetic_field_t": magnetic_field_t,
            },
            "time_s": series["time"],
            "pressure_pa": series["pressure"],
            "v": series["velocity"],
            "particle_velocity_m_s": series["velocity"],
            "J": series["current_density"],
            "current_density_a_m2": series["current_density"],
            "units": {
                "time": "s",
                "pressure": "Pa",
                "particle_velocity_v": "m/s",
                "v": "m/s",
                "current_density_J": "A/m^2",
                "J": "A/m^2",
                "frequency": "Hz",
                "intensity": "W/m^2",
                "magnetic_field": "T",
                "density": "kg/m^3",
                "conductivity": "S/m",
                "speed_of_sound": "m/s",
            },
            "calculation_assumptions": series["calculation_assumptions"],
            "limitations": series["model_limitations"],
        }
    except (CalculationError, ValueError, ZeroDivisionError, ArithmeticError) as exc:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "status": "error",
                "success": False,
                "message": str(exc),
            },
        )