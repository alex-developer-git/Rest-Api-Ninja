from ninja import Router
from ninja_jwt.authentication import JWTAuth
from .schemas import RegisterSchema, UserOutSchema
from django.contrib.auth import get_user_model

router = Router()
jwt_auth = JWTAuth()
User = get_user_model()


@router.post("/register", response={201: UserOutSchema, 400: dict})
def register(request, payload: RegisterSchema):
    if payload.password != payload.password_confirm:
        return 400, {"detail": "Password doesn't match."}

    if User.objects.filter(username=payload.username).exists():
        return 400, {"detail": "Username already exists"}

    if payload.email and User.objects.filter(email=payload.email).exists():
        return 400, {"detail": "Email already exists."}

    user = User.objects.create_user(username=payload.username, email=payload.email,
                                    password=payload.password)
    return 201, user


@router.get("/me", auth=jwt_auth, response={200: UserOutSchema, 401: dict})
def me(request):
    return request.user
