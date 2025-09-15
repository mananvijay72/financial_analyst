from pydantic import BaseModel, Field

class IntentExtraction(BaseModel):
    description: str = Field(
        description="A brief description of the event."
    )
    is_quant: bool = Field(
        description="Whether the event is quantitative or not (stock, crypto)."
    )

    is_balancing: bool = Field(
        default=False,
        description="Whether the event involves portfolio balancing."
    )
    confidence_score: float = Field(
        default=0.0,
        description="Confidence score of the event extraction between 0 and 1."
    )

