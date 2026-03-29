from django.contrib import admin
from django.urls import path
from ninja import NinjaAPI
from apps.users.api import router as users_router
from apps.task_manager.api import router as manager_router
from apps.ecommerce.api import router as ecommerce_router
from apps.movies.api import router as movies_router
from apps.blog.api import router as blog_router
from apps.monitoring.api import router as monitoring_router
from apps.library.api import router as library_router
from apps.education.api import router as education_router
from ninja_jwt.routers.obtain import obtain_pair_router
from ninja_jwt.routers.verify import verify_router


api = NinjaAPI(title="users API")
api.add_router("/users", users_router)
api.add_router("/token", obtain_pair_router)
api.add_router("/token/verify", verify_router)
api.add_router("/tasks", manager_router)
api.add_router("/shop", ecommerce_router)
api.add_router("/movies", movies_router)
api.add_router("/blog", blog_router)
api.add_router("/monitoring", monitoring_router)
api.add_router("/library", library_router)
api.add_router("/education", education_router)
urlpatterns = [
    path('admin/', admin.site.urls),
    path("api/", api.urls)
]
