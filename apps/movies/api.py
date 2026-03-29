from django.db.models import Avg
from django.shortcuts import get_object_or_404
from ninja import Router
from ninja_jwt.authentication import JWTAuth
from .models import Movie, Genre, Review
from .schemas import (MovieCreateSchema, MovieUpdateSchema, MovieOutSchema, GenreCreateSchema, GenreSchema,
                      ReviewCreateSchema, ReviewOutSchema)

router = Router(auth=JWTAuth())


def serialize_movie(movie: Movie):
    return {"id": movie.id, "title": movie.title, "description": movie.description,
            "release_date": str(movie.release_date),
            "rating": movie.rating, "genres": [g.name for g in movie.genres.all()]}


@router.post("/genres", response=GenreSchema)
def create_genre(request, payload: GenreCreateSchema):
    genre = Genre.objects.create(**payload.dict())
    return genre


@router.post("/create", response=MovieOutSchema)
def create_movie(request, payload: MovieCreateSchema):
    movie = Movie.objects.create(title=payload.title, description=payload.description,
                                 release_date=payload.release_date)
    movie.genres.set(payload.genre_ids)
    return serialize_movie(movie)


@router.get("/get", response=list[MovieOutSchema])
def list_movies(request, genre: int = None, min_rating: float = None, search: str = None):
    qs = Movie.objects.all()
    if genre:
        qs = qs.filter(genres__id=genre)
    if min_rating:
        qs = qs.filter(rating__gte=min_rating)
    if search:
        qs = qs.filter(title__icontains=search)
    return [serialize_movie(m) for m in qs.distinct()]


@router.get("/get/{movie_id}", response=MovieOutSchema)
def get_movie(request, movie_id: int):
    movie = get_object_or_404(Movie, id=movie_id)
    return serialize_movie(movie)


@router.put("/movies/{movie_id}", response=MovieOutSchema)
def update_movie(request, movie_id: int, payload: MovieUpdateSchema):
    movie = get_object_or_404(Movie, id=movie_id)
    for attr, value in payload.dict(exclude_unset=True).items():
        if attr == "genre_ids":
            movie.genres.set(value)
        else:
            setattr(movie, attr, value)
    movie.save()
    return serialize_movie(movie)


@router.delete("/movies/{movie_id}")
def delete_movie(request, movie_id: int):
    movie = get_object_or_404(Movie, id=movie_id)
    movie.delete()
    return {"success": True}


@router.post("/add_review", response=ReviewOutSchema)
def add_review(request, payload: ReviewCreateSchema):
    movie = get_object_or_404(Movie, id=payload.movie_id)
    review = Review.objects.create(user=request.user, movie=movie, text=payload.text, rating=payload.rating)
    avg_rating = movie.reviews.aggregate(avg=Avg("rating"))["avg"] or 0
    movie.rating = round(avg_rating, 2)
    movie.save(update_fields=["rating"])
    return {"id": review.id, "user_id": review.user_id, "text": review.text, "rating": review.rating,
            "created_at": review.created_at.isoformat()}


@router.get("/{movie_id}/reviews", response=list[ReviewOutSchema])
def get_reviews(request, movie_id: int):
    reviews = Review.objects.filter(movie_id=movie_id)
    return [
        {"id": r.id, "user_id": r.user_id, "text": r.text, "rating": r.rating, "created_at": r.created_at.isoformat()}
        for r in reviews]
