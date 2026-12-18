from pydantic import Field, ConfigDict, model_validator

from application.schemas.base import BasePublishedSchema, BaseCreatedAtSchema


class LocationCreateUpdateSchema(BasePublishedSchema):
    model_config = ConfigDict(from_attributes=True)
    name: str = Field(min_length=1, max_length=256, description="Name of the location")
    latitude: float | None = Field(None, ge=-90, le=90, description="Latitude of the location")
    longitude: float | None = Field(None, ge=-180, le=180, description="Longitude of the location")

    @model_validator(mode='after')
    def check_coordinates(self) -> "LocationCreateUpdateSchema":
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError('latitude and longitude must be provided together')
        return self


class LocationSchema(BasePublishedSchema, BaseCreatedAtSchema):
    model_config = ConfigDict(from_attributes=True)
    id: int = Field(description='ID')
    name: str = Field(min_length=1, max_length=256, description="Name of the location")
    latitude: float | None = Field(None, description="Latitude of the location")
    longitude: float | None = Field(None, description="Longitude of the location")
