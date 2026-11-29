
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlmodel import Session

from app import store
from app.auth.dependencies import get_current_user, require_teacher
from app.database import get_session
from app.models import User
from app.schemas import (
    CorrectRequest,
    CorrectResponse,
    ExerciseOut,
    GenerateRequest,
    GenerateResponse,
)
from app.services import ai


router = APIRouter(prefix="/api", tags=["IA"])


@router.post(
    "/correct",
    response_model=CorrectResponse,
    summary="Corrige uma frase com IA (usuário logado)",
)
async def correct(
    body: CorrectRequest,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> CorrectResponse:

    stored = store.get_exercise(
        session,
        body.exercise_id,
    )

    situation = body.situation or (
        stored.situation if stored else None
    )

    reference = body.suggestion or (
        stored.suggestion if stored else None
    )

    topic_id = stored.topic_id if stored else "custom"

    if not situation:
        raise HTTPException(
            status_code=404,
            detail="Exercício não encontrado. Gere os exercícios novamente ou envie 'situation' na requisição.",
        )

    try:
        result = await ai.correct_answer(
            situation,
            reference,
            body.answer,
        )

    except ai.AINotConfiguredError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        )

    except ai.AIServiceError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc),
        )

    final_suggestion = (
        result.get("suggestion") or reference or ""
    )

    try:
        store.save_attempt(
            session=session,
            user_id=current_user.id,
            user_name=current_user.name,
            exercise_id=body.exercise_id,
            topic_id=topic_id,
            situation=situation,
            answer=body.answer,
            correct=bool(result["correct"]),
            feedback=result["feedback"],
            suggestion=final_suggestion,
        )

        session.commit()

    except SQLAlchemyError:
        session.rollback()

        raise HTTPException(
            status_code=500,
            detail="Não foi possível salvar a tentativa no banco de dados.",
        )

    return CorrectResponse(
        correct=bool(result["correct"]),
        feedback=result["feedback"],
        suggestion=final_suggestion,
    )


@router.post(
    "/generate",
    response_model=GenerateResponse,
    summary="Gera exercícios de um tópico com IA (somente professor)",
)
async def generate(
    body: GenerateRequest,
    teacher: User = Depends(require_teacher),
    session: Session = Depends(get_session),
) -> GenerateResponse:

    try:
        generated = await ai.generate_exercises(
            body.topic,
            body.count,
        )

    except ai.AINotConfiguredError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        )

    except ai.AIServiceError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc),
        )

    batch_id = uuid4().hex[:8]
    topic_id = f"topic-{batch_id}"

    exercises = []

    try:
        store.save_topic(
            session=session,
            topic_id=topic_id,
            title=body.topic,
            description=f"Trilha gerada por {teacher.name} com {len(generated)} exercícios.",
            level=1,
        )

        for i, g in enumerate(generated, start=1):
            exercise_id = f"gen-{batch_id}-{i}"

            store.save_exercise(
                session=session,
                exercise_id=exercise_id,
                situation=g.situation,
                suggestion=g.suggestion,
                topic_id=topic_id,
                level=g.level,
                hint=g.hint,
            )

            exercises.append(
                ExerciseOut(
                    id=exercise_id,
                    level=g.level,
                    situation=g.situation,
                    hint=g.hint,
                    suggestion=g.suggestion,
                )
            )

        session.commit()

    except SQLAlchemyError:
        session.rollback()

        raise HTTPException(
            status_code=500,
            detail="Não foi possível salvar a trilha e seus exercícios no banco de dados.",
        )

    return GenerateResponse(
        topic_id=topic_id,
        exercises=exercises,
    )
