from pydantic import BaseModel, Field

class EventExtraction(BaseModel):
    description: str = Field(
        description="A brief description of the event."
    )
    is_quant: bool = Field(
        description="Whether the event is quantitative or not (stock, crypto)."
    )
    confidence_score: float = Field(
        default=0.0,
        description="Confidence score of the event extraction between 0 and 1."
    )


