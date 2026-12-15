
from pydantic import BaseModel, ConfigDict, EmailStr


# Schema for creating a student
class StudentCreate(BaseModel):
    name: str
    email: EmailStr
    age: int


# Schema for updating a student
class StudentUpdate(BaseModel):
    name: str
    email: EmailStr
    age: int


# Schema for returning student details
class StudentResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    age: int

    model_config = ConfigDict(from_attributes=True)
