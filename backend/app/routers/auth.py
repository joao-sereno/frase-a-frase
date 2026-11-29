
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app import store
from app.auth.dependencies import get_current_user
from app.auth.security import create_access_token, verify_password
from app.database import get_session
from app.models import User
from app.schemas import TokenResponse, UserCreate, UserLogin, UserOut


router = APIRouter(
    prefix="/api/auth",
    tags=["Autenticação"],
)


def _build_token_response(user: User) -> TokenResponse:
    token = create_access_token(
        subject=user.id,
        role=user.role,
    )

    return TokenResponse(
        access_token=token,
        user=UserOut(
            id=user.id,
            name=user.name,
            email=user.email,
            role=user.role,
        ),
    )


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Cadastra um novo usuário",
)
def register(
    body: UserCreate,
    session: Session = Depends(get_session),
) -> TokenResponse:

    try:
        user = store.create_user(
            session=session,
            name=body.name,
            email=body.email,
            password=body.password,
            role=body.role,
        )

        session.commit()
        session.refresh(user)

    except ValueError as exc:
        session.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )

    except IntegrityError:
        session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível cadastrar o usuário. Verifique os dados informados.",
        )

    return _build_token_response(user)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login via JSON (para o frontend)",
)
def login(
    body: UserLogin,
    session: Session = Depends(get_session),
) -> TokenResponse:

    user = store.get_user_by_email(
        session,
        body.email,
    )

    if not user or not verify_password(
        body.password,
        user.hashed_password,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos.",
        )

    return _build_token_response(user)


@router.post(
    "/token",
    response_model=TokenResponse,
    summary="Login OAuth2 (usado pelo botão Authorize do /docs)",
)
def login_swagger_form(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session),
) -> TokenResponse:

    user = store.get_user_by_email(
        session,
        form_data.username,
    )

    if not user or not verify_password(
        form_data.password,
        user.hashed_password,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return _build_token_response(user)


@router.get(
    "/me",
    response_model=UserOut,
    summary="Retorna os dados do usuário autenticado",
)
def me(
    current_user: User = Depends(get_current_user),
) -> UserOut:

    return UserOut(
        id=current_user.id,
        name=current_user.name,
        email=current_user.email,
        role=current_user.role,
    )
