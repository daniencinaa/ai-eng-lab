from pydantic import BaseModel, Field


class ExtractRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Texto libre del que extraer información")


class ExtractedContact(BaseModel):
    nombre: str | None = Field(None, description="Nombre completo de la persona")
    email: str | None = Field(None, description="Dirección de correo electrónico")
    intencion: str | None = Field(None, description="Intención principal del mensaje")


class ExtractResponse(BaseModel):
    data: ExtractedContact
    model: str
    input_tokens: int
    output_tokens: int
    costo_estimado_usd: float
