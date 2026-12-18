from pydantic import BaseModel


class DepartmentCreate(BaseModel):
    department_name: str
    department_head: str
    location: str


class DepartmentResponse(BaseModel):
    id: int
    department_name: str
    department_head: str
    location: str

    model_config = {
        "from_attributes": True
    }