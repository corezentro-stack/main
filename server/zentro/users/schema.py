import graphene
from django.contrib.auth.models import User
from graphene_django import DjangoObjectType
from django.contrib.auth.hashers import make_password
import jwt
from datetime import datetime, timedelta
from django.conf import settings
from django.contrib.auth import authenticate

class UserType(DjangoObjectType):
    class Meta:
        model = User
        fields = ("id", "username", "email")

class Query(graphene.ObjectType):
    users = graphene.List(UserType)

    def resolve_users(root, info):
        return User.objects.all()

class RegisterUser(graphene.Mutation):
    user = graphene.Field(UserType)
    success = graphene.Boolean()
    message = graphene.String()

    class Arguments:
        username = graphene.String(required=True)
        email = graphene.String(required=True)
        password = graphene.String(required=True)

    def mutate(self, info, username, email, password):
        if User.objects.filter(username=username).exists():
            return RegisterUser(
                user=None,
                success=False,
                message="Username already exists"
            )

        user = User.objects.create(
            username=username,
            email=email,
            password=make_password(password)
        )

        return RegisterUser(
            user=user,
            success=True,
            message="User registered successfully"
        )

class Mutation(graphene.ObjectType):
    register_user = RegisterUser.Field()

class LoginUser(graphene.Mutation):
    access_token = graphene.String()
    refresh_token = graphene.String()
    success = graphene.Boolean()
    message = graphene.String()

    class Arguments:
        username = graphene.String(required=True)
        password = graphene.String(required=True)

    def mutate(self, info, username, password):
        user = authenticate(username=username, password=password)
        if user is None:
            return LoginUser(
                access_token=None,
                refresh_token=None,
                success=False,
                message="Invalid username or password"
            )

        # Access token (short-lived, 15 min)
        access_payload = {
            "id": user.id,
            "username": user.username,
            "exp": datetime.utcnow() + timedelta(minutes=15)
        }
        access_token = jwt.encode(access_payload, settings.SECRET_KEY, algorithm="HS256")

        # Refresh token (long-lived, 7 days)
        refresh_payload = {
            "id": user.id,
            "username": user.username,
            "exp": datetime.utcnow() + timedelta(days=7)
        }
        refresh_token = jwt.encode(refresh_payload, settings.SECRET_KEY, algorithm="HS256")

        return LoginUser(
            access_token=access_token,
            refresh_token=refresh_token,
            success=True,
            message="Login successful"
        )

class Mutation(graphene.ObjectType):
    register_user = RegisterUser.Field()
    login_user = LoginUser.Field()

