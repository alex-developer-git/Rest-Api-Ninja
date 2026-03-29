from django.shortcuts import get_object_or_404
from ninja import Router
from ninja_jwt.authentication import JWTAuth
from .models import Genre, Book, Rental
from .schemas import (GenreCreateSchema, GenreOutSchema, BookCreateSchema,
                      BookUpdateSchema, BookOutSchema, RentalCreateSchema, RentalOutSchema, )

router = Router(auth=JWTAuth())


def serialize_book(book: Book) -> dict:
    """
    Convert a Book instance into a serializable dictionary.
    """
    return {"id": book.id, "title": book.title, "author": book.author,
            "genre": book.genre.name, "description": book.description, "available": book.available,
            "created_at": book.created_at.isoformat(), }


def serialize_rental(rental: Rental) -> dict:
    """
    Convert a Rental instance into a serializable dictionary.
    """
    return {"id": rental.id, "user_id": rental.user_id, "book_id": rental.book_id,
            "rented_at": rental.rented_at.isoformat(), "due_date": str(rental.due_date),
            "returned": rental.returned, }


@router.post("/genres", response=GenreOutSchema)
def create_genre(request, payload: GenreCreateSchema) -> Genre:
    """
    Create a new genre.
    """
    genre = Genre.objects.create(name=payload.name)
    return genre


@router.post("/create-books", response=BookOutSchema)
def create_book(request, payload: BookCreateSchema) -> dict:
    """
    Create a new book.
    """
    genre = get_object_or_404(Genre, id=payload.genre_id)
    book = Book.objects.create(title=payload.title, author=payload.author,
                               genre=genre, description=payload.description, )
    return serialize_book(book)


@router.get("/get-books", response=list[BookOutSchema])
def list_books(request, title: str = None, author: str = None, genre: str = None) -> list[dict]:
    """
    Retrieve books with optional search by title, author, or genre.
    """
    qs = Book.objects.select_related("genre").all()
    if title:
        qs = qs.filter(title__icontains=title)
    if author:
        qs = qs.filter(author__icontains=author)
    if genre:
        qs = qs.filter(genre__name__icontains=genre)
    return [serialize_book(book) for book in qs]


@router.get("/get-book/{book_id}", response=BookOutSchema)
def get_book(request, book_id: int) -> dict:
    """
    Retrieve a single book by its ID.
    """
    book = get_object_or_404(Book.objects.select_related("genre"), id=book_id)
    return serialize_book(book)


@router.put("/books/{book_id}", response=BookOutSchema)
def update_book(request, book_id: int, payload: BookUpdateSchema) -> dict:
    """
    Update a book.
    """
    book = get_object_or_404(Book, id=book_id)
    data = payload.dict(exclude_unset=True)
    if "genre_id" in data:
        genre = get_object_or_404(Genre, id=data.pop("genre_id"))
        book.genre = genre
    for attr, value in data.items():
        setattr(book, attr, value)
    book.save()
    return serialize_book(book)


@router.delete("/books/{book_id}", response=dict)
def delete_book(request, book_id: int) -> dict:
    """
    Delete a book by its ID.
    """
    book = get_object_or_404(Book, id=book_id)
    book.delete()
    return {"success": True}


@router.post("/books/{book_id}/rent", response={200: RentalOutSchema, 400: dict})
def rent_book(request, book_id: int, payload: RentalCreateSchema):
    """
    Rent a book if it is available.
    """
    book = get_object_or_404(Book, id=book_id)
    if not book.available:
        return 400, {"message": "Book is not available"}
    rental = Rental.objects.create(user=request.user, book=book, due_date=payload.due_date, )
    book.available = False
    book.save(update_fields=["available"])
    return 200, serialize_rental(rental)


@router.post("/rentals/{rental_id}/return", response={200: RentalOutSchema, 400: dict})
def return_book(request, rental_id: int):
    """
    Return a rented book.
    """
    rental = get_object_or_404(Rental, id=rental_id, user=request.user)
    if rental.returned:
        return 400, {"message": "Book already returned"}
    rental.returned = True
    rental.save(update_fields=["returned"])
    rental.book.available = True
    rental.book.save(update_fields=["available"])
    return 200, serialize_rental(rental)


@router.get("/rentals", response=list[RentalOutSchema])
def list_rentals(request) -> list[dict]:
    """
    Retrieve all rentals of the authenticated user.
    """
    rentals = Rental.objects.filter(user=request.user)
    return [serialize_rental(rental) for rental in rentals]
