from pydantic import BaseModel, ConfigDict, Field


class TissueProperties(BaseModel):
    tissue_type: str = Field(..., examples=["string"])
    density: float = Field(..., gt=0, examples=[1000])
    conductivity: float = Field(..., gt=0, examples=[0.5])
    speed_of_sound: float = Field(..., gt=0, examples=[1500])

    model_config = ConfigDict(extra="forbid")


class LipusParameters(BaseModel):
    frequency_mhz: float = Field(..., gt=0, examples=[1])
    intensity_mw_cm2: float = Field(..., gt=0, examples=[30])

    model_config = ConfigDict(extra="forbid")


class MagneticField(BaseModel):
    magnetic_field_mt: float = Field(..., gt=0, examples=[10])

    model_config = ConfigDict(extra="forbid")


class TimeSeriesCalculationRequest(BaseModel):
    tissue: TissueProperties
    lipus: LipusParameters
    magnetic: MagneticField

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "tissue": {
                        "tissue_type": "string",
                        "density": 1000,
                        "conductivity": 0.5,
                        "speed_of_sound": 1500,
                    },
                    "lipus": {
                        "frequency_mhz": 1,
                        "intensity_mw_cm2": 30,
                    },
                    "magnetic": {
                        "magnetic_field_mt": 10,
                    },
                }
            ]
        },
    )
