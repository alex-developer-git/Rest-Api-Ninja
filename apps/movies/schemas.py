from typing import List, Optional
from ninja import Schema


class GenreSchema(Schema):
    id: int
    name: str


class GenreCreateSchema(Schema):
    name: str


class MovieCreateSchema(Schema):
    title: str
    description: Optional[str] = ""
    release_date: str
    genre_ids: List[int]


class MovieUpdateSchema(Schema):
    title: Optional[str] = None
    description: Optional[str] = None
    release_date: Optional[str] = None
    genre_ids: Optional[List[int]] = None


class MovieOutSchema(Schema):
    id: int
    title: str
    description: str
    release_date: str
    rating: float
    genres: List[str]


class ReviewCreateSchema(Schema):
    movie_id: int
    text: str
    rating: int


class ReviewOutSchema(Schema):
    id: int
    user_id: int
    text: str
    rating: int
    created_at: str
