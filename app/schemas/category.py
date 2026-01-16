from pydantic import BaseModel


class CategoryAddSchema(BaseModel):
    name: str
    description: str
    slug: str