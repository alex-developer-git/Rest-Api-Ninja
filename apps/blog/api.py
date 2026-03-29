from django.shortcuts import get_object_or_404
from ninja import Router
from ninja_jwt.authentication import JWTAuth
from .models import Tag, Post, Comment
from .schemas import (TagCreateSchema, TagOutSchema, PostCreateSchema, PostUpdateSchema, PostOutSchema,
                      CommentCreateSchema, CommentOutSchema, )

router = Router(auth=JWTAuth())


def serialize_post(post: Post):
    """
    Convert a Post instance into a serializable dictionary.
    """
    return {"id": post.id, "author_id": post.author_id, "title": post.title, "content": post.content,
            "tags": [tag.name for tag in post.tags.all()], "created_at": post.created_at.isoformat(),
            "updated_at": post.updated_at.isoformat(), }


@router.post("/tags", response=TagOutSchema)
def create_tag(request, payload: TagCreateSchema):
    """
    Create a new tag.
    """
    tag = Tag.objects.create(name=payload.name)
    return tag


@router.post("/posts", response=PostOutSchema)
def create_post(request, payload: PostCreateSchema):
    """
    Create a new blog post for the authenticated user.
    """
    post = Post.objects.create(author=request.user, title=payload.title, content=payload.content, )
    post.tags.set(payload.tag_ids)
    return serialize_post(post)


@router.get("/posts", response=list[PostOutSchema])
def list_posts(request, search: str = None, tag: int = None):
    """
    Retrieve a list of posts with optional filtering.
    """
    qs = Post.objects.all()
    if search:
        qs = qs.filter(title__icontains=search)
    if tag:
        qs = qs.filter(tags__id=tag)
    return [serialize_post(post) for post in qs.distinct()]


@router.get("/posts/{post_id}", response=PostOutSchema)
def get_post(request, post_id: int):
    """
    Retrieve a single post by its ID.
    """
    post = get_object_or_404(Post, id=post_id)
    return serialize_post(post)


@router.put("/posts/{post_id}", response={200: PostOutSchema, 403: dict})
def update_post(request, post_id: int, payload: PostUpdateSchema):
    """
    Update a post if the current user is the author.
    """
    post = get_object_or_404(Post, id=post_id)
    if post.author != request.user:
        return 403, {"message": "You cannot edit this post"}
    for attr, value in payload.dict(exclude_unset=True).items():
        if attr == "tag_ids":
            post.tags.set(value)
        else:
            setattr(post, attr, value)
    post.save()
    return 200, serialize_post(post)


@router.delete("/posts/{post_id}", response={200: dict, 403: dict})
def delete_post(request, post_id: int):
    """
    Delete a post if the current user is the author.
    """
    post = get_object_or_404(Post, id=post_id)
    if post.author != request.user:
        return 403, {"message": "You cannot delete this post"}
    post.delete()
    return 200, {"success": True}


@router.post("/posts/{post_id}/comments", response=CommentOutSchema)
def add_comment(request, post_id: int, payload: CommentCreateSchema):
    """
    Add a comment to a specific post.
    """
    post = get_object_or_404(Post, id=post_id)
    comment = Comment.objects.create(author=request.user, post=post, content=payload.content, )
    return {"id": comment.id, "author_id": comment.author_id, "post_id": comment.post_id, "content": comment.content,
            "created_at": comment.created_at.isoformat(), }


@router.get("/posts/{post_id}/comments", response=list[CommentOutSchema])
def list_comments(request, post_id: int):
    """
    Retrieve all comments for a specific post.
    """
    comments = Comment.objects.filter(post_id=post_id)
    return [{"id": comment.id, "author_id": comment.author_id, "post_id": comment.post_id, "content": comment.content,
             "created_at": comment.created_at.isoformat(), } for comment in comments]
