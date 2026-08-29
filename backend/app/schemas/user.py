"""
Step 5 concept: Pydantic schemas define the *shape* of data going in/out of
the API. They're separate from SQLAlchemy models (which define the DB table)
on purpose:
  - UserCreate  -> what the client must send to register (includes password)
  - UserOut     -> what we send back (never includes password/hash)
This separation is how we avoid ever leaking a password hash in a response.
"""
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=100)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    is_admin: bool
    created_at: datetime

    class Config:
        from_attributes = True  # lets Pydantic read data straight off a SQLAlchemy object


class UserUpdate(BaseModel):
    name: str | None = None
    password: str | None = Field(default=None, min_length=8, max_length=100)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str | None = None  # "subject" of the token -> we store the user id here
