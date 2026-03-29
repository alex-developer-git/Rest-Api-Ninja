# REST API Ninja

A modular REST API project built with **Django** and **Django Ninja**, covering multiple real-world domains such as task management, e-commerce, blogging, and more.

This project demonstrates clean architecture, authentication, filtering, and scalable API design.

---

## 📌 Features

###  Authentication

* JWT-based authentication using `django-ninja-jwt`
* Protected endpoints for user-specific actions

###  Task Manager

* CRUD operations for tasks
* Filter tasks by status (completed / pending)
* Sort by creation date or deadline
* User-specific task ownership

###  E-commerce

* CRUD operations for products
* Cart management (add/remove items)
* Order creation from cart
* Order status tracking (pending, shipped, delivered)

###  Movie Collection

* CRUD for movies
* Genres and reviews support
* Filtering by genre, rating, release date
* Search by partial title match

###  Blog Platform

* CRUD for posts
* Comments system
* Tag management
* Authenticated post creation/editing

###  Server Monitoring

* Track servers and their metrics
* Monitor CPU, memory, and load
* Alert creation on critical thresholds

###  Book Library

* CRUD for books
* Search by title, author, genre
* Book rental system

###  Education System

* Manage students and courses
* Enroll students in courses
* Assign grades
* Calculate average course scores

---

##  Tech Stack

* Python 3.11+
* Django
* Django Ninja
* django-ninja-jwt
* SQLite (default)

---

## ⚙ Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/rest-api-ninja.git
cd rest-api-ninja
```

### 2. Create virtual environment

```bash
python -m venv .venv
```

Activate it:

* Windows:

```bash
.venv\Scripts\activate
```

* Linux/Mac:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

##  Environment Variables

Create a `.env` file in the project root:

```env
DJANGO_SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
```

️ Do not commit your `.env` file.

---

## 🗄 Database

Apply migrations:

```bash
python manage.py migrate
```

Create superuser (optional):

```bash
python manage.py createsuperuser
```

---

## ▶ Run the project

```bash
python manage.py runserver
```

---

##  API Documentation

Swagger UI is available at:

```
http://127.0.0.1:8000/api/docs
```

---

##  Testing API

You can test endpoints using:

* Swagger UI
* Postman

---

##  Project Structure

```
apps/
├── users
├── task_manager
├── ecommerce
├── movies
├── blog
├── monitoring
├── library
├── education
```

---

##  Security Notes

* Sensitive data is stored in `.env`
* `.env` is excluded via `.gitignore`
* SECRET_KEY is not hardcoded

---

##  Future Improvements

* Add unit tests
* Improve validation and error handling
* Add role-based permissions
* Deploy to cloud (Docker + CI/CD)

---

##  Author

Developed as a learning project to practice Django REST API design and architecture.

---

##  License

This project is open-source and available for educational purposes.
