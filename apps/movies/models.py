from django.db import models
from django.conf import settings


class Genre(models.Model):
    """
    Represents a movie genre.
    """
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Movie(models.Model):
    """
    Represents a movie with basic information, rating, and associated genres.
    """
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    release_date = models.DateField()
    rating = models.FloatField(default=0)
    genres = models.ManyToManyField(Genre, related_name="movies")

    def __str__(self):
        return self.title


class Review(models.Model):
    """
    Represents a user review for a movie, including text and rating.
    Automatically updates movie rating based on average of reviews.
    """
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="reviews")
    text = models.TextField()
    rating = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.movie} - {self.user}"
