
import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session

from app import store
from app.auth.security import decode_access_token
from app.database import get_session
from app.models import User


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/auth/token"
)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: Session = Depends(get_session),
) -> User:

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token inválido ou expirado. Faça login novamente.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_access_token(token)
        user_id: str | None = payload.get("sub")

        if not user_id:
            raise credentials_exception

    except jwt.PyJWTError:
        raise credentials_exception

    user = store.get_user_by_id(session, user_id)

    if not user:
        raise credentials_exception

    return user


def require_teacher(
    current_user: User = Depends(get_current_user),
) -> User:

    if current_user.role != "teacher":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso restrito a professores",
        )

    return current_user
