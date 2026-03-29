from typing import List, Optional
from ninja import Schema


class TagCreateSchema(Schema):
    name: str


class TagOutSchema(Schema):
    id: int
    name: str


class PostCreateSchema(Schema):
    title: str
    content: str
    tag_ids: List[int] = []


class PostUpdateSchema(Schema):
    title: Optional[str] = None
    content: Optional[str] = None
    tag_ids: Optional[List[int]] = None


class PostOutSchema(Schema):
    id: int
    author_id: int
    title: str
    content: str
    tags: List[str]
    created_at: str
    updated_at: str


class CommentCreateSchema(Schema):
    content: str


class CommentOutSchema(Schema):
    id: int
    author_id: int
    post_id: int
    content: str
    created_at: str