import datetime
import os
import uuid

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from dotenv import load_dotenv
from sqlalchemy.orm import Session

import models
from custom_exceptions.conflict_exception import ConflictException
from custom_exceptions.not_found_exception import NotFoundException
from custom_exceptions.unauthorized_exception import UnauthorizedException
from dtos.users import RegisterUserReq, UpdateUserReq
from services.abc_user_service import ABCUserService

load_dotenv()


class UserService(ABCUserService):
    def __init__(self, _repository: Session):
        self._repository = _repository
        self.ph = PasswordHasher()

    def get_all(self) -> list[models.User]:
        return self._repository.query(models.User).all()

    def get_user_by_username(self, username: str) -> models.User | None:
        return (
            self._repository.query(models.User)
            .filter_by(username=username)
            .first()
        )

    def get_user_by_email(self, email: str) -> models.User | None:
        return (
            self._repository.query(models.User)
            .filter_by(email=email)
            .first()
        )

    def get_by_id(self, _id: int) -> models.User:
        user = self._repository.query(models.User).filter_by(id=_id).first()
        if user is None:
            raise NotFoundException(f"user {_id} not found")
        return user

    def register(self, req: RegisterUserReq) -> models.User:
        if self.get_user_by_username(req.username) is not None:
            raise ConflictException(f"username {req.username} is already taken")

        if self.get_user_by_email(req.email) is not None:
            raise ConflictException(f"email {req.email} already exists")

        hashed_password = self.ph.hash(req.password)

        user = models.User(
            username=req.username,
            email=req.email,
            hashed_password=hashed_password)

        self._repository.add(user)
        self._repository.commit()
        return user

    def update(self, _id: int, req: UpdateUserReq) -> models.User:
        user = self.get_by_id(_id)

        if req.username is not None and req.username != user.username:
            if (
                self._repository.query(models.User)
                .filter_by(username=req.username)
                .first()
                is not None
            ):
                raise ConflictException(f"username {req.username} already exists")
            user.username = req.username

        if req.email is not None and req.email != user.email:
            if (
                self._repository.query(models.User).filter_by(email=req.email).first()
                is not None
            ):
                raise ConflictException(f"email {req.email} already exists")
            user.email = req.email

        self._repository.commit()
        return user

    def delete(self, _id: int) -> None:
        user = self.get_by_id(_id)
        self._repository.delete(user)
        self._repository.commit()


    def login(self, username: str, password: str) -> str:
        user = self.get_user_by_username(username)

        if user is None:
            raise UnauthorizedException('username or password incorrect')

        try:
            self.ph.verify(user.hashed_password, password)
        except VerifyMismatchError:
            raise UnauthorizedException("username or password incorrect")

        token_key = os.getenv('TOKEN_KEY')

        payload = {
            'sub': str(user.id),
            'name': user.username,
            'jti': str(uuid.uuid4()),
            'exp': datetime.datetime.now(datetime.UTC) + datetime.timedelta(days=7),
        }

        return jwt.encode(payload, token_key, algorithm='HS512')

    def get_user_by_access_token(self, access_token: str) -> models.User | None:
        token_key = os.getenv('TOKEN_KEY')

        try:
            payload = jwt.decode(access_token, token_key, algorithms=['HS512'])
        except jwt.PyJWTError:
            return None

        return self._repository.query(models.User).filter_by(id=int(payload['sub'])).first()
