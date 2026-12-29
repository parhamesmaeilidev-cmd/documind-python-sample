"""Validation boundary shared by the API and the public example."""
import re
from datetime import date
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, model_validator

class Row(BaseModel):
    confidence: float | None = Field(default=None,ge=0,le=100)
    text: str
    page: int = Field(ge=0,le=4)
    y: float = Field(allow_inf_nan=False)

class Invoice(BaseModel):
    model_config=ConfigDict(strict=True, extra='forbid')
    name: str
    added: str | None = None
    sample: bool
    approved: bool
    fields: list[str] = Field(min_length=6,max_length=6)
    currency: str
    lines: list[Row]
    refs: list[int] = Field(min_length=6,max_length=6)
    images: list[str] = Field(min_length=1,max_length=5)
    ocrPages: list[int]

    @model_validator(mode='after')
    def validate_invoice(self):
        if any(not s.startswith('data:image/jpeg;base64,') for s in self.images):
            raise ValueError('Expected a JPEG preview')
        if any(i < -1 or i >= len(self.lines) for i in self.refs):
            raise ValueError('Invalid source index')
        if any(line.page>=len(self.images) for line in self.lines):
            raise ValueError('Invalid page')
        if self.approved:
            supplier, number, issued, *amounts = self.fields
            if not supplier.strip() or not number.strip() or not re.fullmatch('[A-Z]{3}',self.currency):
                raise ValueError('Incomplete invoice')
            if date.fromisoformat(issued).isoformat()!=issued or issued<'1900-03-01':
                raise ValueError('Invalid date')
            if not all(re.fullmatch(r'[0-9]{1,12}(?:\.[0-9]{1,2})?',s) for s in amounts):
                raise ValueError('Invalid amount')
            subtotal,tax,total=map(Decimal,amounts)
            if subtotal+tax!=total:
                raise ValueError('Inconsistent total')
        return self

class Workspace(BaseModel):
    version: int = Field(ge=0)
    docs: list[Invoice] | None = Field(max_length=13)

