from typing import Optional
from ninja import Schema


class GenreCreateSchema(Schema):
    name: str


class GenreOutSchema(Schema):
    id: int
    name: str


class BookCreateSchema(Schema):
    title: str
    author: str
    genre_id: int
    description: Optional[str] = ""


class BookUpdateSchema(Schema):
    title: Optional[str] = None
    author: Optional[str] = None
    genre_id: Optional[int] = None
    description: Optional[str] = None
    available: Optional[bool] = None


class BookOutSchema(Schema):
    id: int
    title: str
    author: str
    genre: str
    description: str
    available: bool
    created_at: str


class RentalCreateSchema(Schema):
    due_date: str


class RentalOutSchema(Schema):
    id: int
    user_id: int
    book_id: int
    rented_at: str
    due_date: str
    returned: bool