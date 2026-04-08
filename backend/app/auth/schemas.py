from pydantic import BaseModel, Field


class AdminLoginRequest(BaseModel):
    store_id: int = Field(..., gt=0, description="Store identifier", examples=[1])
    username: str = Field(
        ..., min_length=3, max_length=50, description="Admin username", examples=["admin"]
    )
    password: str = Field(
        ..., min_length=8, max_length=72, description="Admin password", examples=["securepass123"]
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"store_id": 1, "username": "admin", "password": "securepass123"}
            ]
        }
    }


class TableLoginRequest(BaseModel):
    store_id: int = Field(..., gt=0, description="Store identifier", examples=[1])
    table_number: int = Field(..., gt=0, description="Table number", examples=[5])
    password: str = Field(
        ..., min_length=8, max_length=72, description="Table password", examples=["tablepass1"]
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"store_id": 1, "table_number": 5, "password": "tablepass1"}
            ]
        }
    }


class TokenResponse(BaseModel):
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(
        ..., description="Token expiry in seconds", examples=[57600]
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "access_token": "eyJhbGciOiJIUzI1NiIs...",
                    "token_type": "bearer",
                    "expires_in": 57600,
                }
            ]
        }
    }


class TokenVerifyResponse(BaseModel):
    valid: bool = Field(..., description="Whether the token is valid")
    role: str | None = Field(None, description="User role from token")
    store_id: int | None = Field(None, description="Store ID from token")
