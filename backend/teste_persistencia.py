
from pathlib import Path
from tempfile import TemporaryDirectory

from sqlmodel import Session, SQLModel, create_engine

from app import store


def testar_persistencia():

    with TemporaryDirectory() as pasta:
        caminho = Path(pasta) / "teste_sprint4.db"
        url = f"sqlite:///{caminho.as_posix()}"

        engine = create_engine(url)
        SQLModel.metadata.create_all(engine)

        print("\n=== TESTE DE PERSISTENCIA - SPRINT 4 ===\n")

        with Session(engine) as session:

            # 1. Criar usuario
            user = store.create_user(
                session=session,
                name="Aluno Teste",
                email="persistencia@example.com",
                password="Teste123456",
                role="student",
            )

            user_id = user.id
            print("[OK] Usuario criado")

            # 2. Criar trilha
            store.save_topic(
                session=session,
                topic_id="teste-sprint4",
                title="Simple Present - Teste",
                description="Trilha de teste de persistencia",
                level=1,
            )

            print("[OK] Trilha criada")

            # 3. Criar exercicio
            store.save_exercise(
                session=session,
                exercise_id="teste-ex-1",
                situation="Diga que voce acorda cedo.",
                suggestion="I wake up early.",
                topic_id="teste-sprint4",
                level=1,
                hint="Use wake up.",
            )

            print("[OK] Exercicio criado")

            # 4. Registrar tentativa correta
            store.save_attempt(
                session=session,
                user_id=user_id,
                user_name=user.name,
                exercise_id="teste-ex-1",
                topic_id="teste-sprint4",
                situation="Diga que voce acorda cedo.",
                answer="I wake up early.",
                correct=True,
                feedback="Resposta correta.",
                suggestion="I wake up early.",
            )

            # 5. Registrar tentativa incorreta
            store.save_attempt(
                session=session,
                user_id=user_id,
                user_name=user.name,
                exercise_id="teste-ex-1",
                topic_id="teste-sprint4",
                situation="Diga que voce acorda cedo.",
                answer="I wakes up early.",
                correct=False,
                feedback="Erro de conjugacao verbal.",
                suggestion="I wake up early.",
            )

            print("[OK] Duas tentativas registradas")

            session.commit()

            print("[OK] Transacao confirmada")

        # Encerrar conexoes com o banco
        engine.dispose()

        print("\n=== REABRINDO O BANCO ===\n")

        # Criar uma nova conexao
        engine = create_engine(url)

        try:
            with Session(engine) as session:

                # 6. Verificar usuario
                user = store.get_user_by_id(
                    session, user_id
                )

                assert user is not None
                assert user.email == "persistencia@example.com"

                print("[OK] Usuario recuperado")

                # 7. Verificar trilha
                topic = store.get_topic(
                    session, "teste-sprint4"
                )

                assert topic is not None

                print("[OK] Trilha recuperada")

                # 8. Verificar exercicio
                exercises = store.list_exercises_by_topic(
                    session, "teste-sprint4"
                )

                assert len(exercises) == 1
                assert exercises[0].id == "teste-ex-1"

                print("[OK] Exercicio recuperado")

                # 9. Verificar tentativas
                attempts = store.list_attempts(
                    session, user_id
                )

                assert len(attempts) == 2

                print("[OK] Tentativas recuperadas")

                # 10. Verificar estatisticas
                stats = store.get_stats(
                    session, user_id
                )

                assert stats["total_attempts"] == 2
                assert stats["correct_count"] == 1
                assert stats["incorrect_count"] == 1
                assert stats["accuracy_rate"] == 50.0
                assert len(stats["errors_by_topic"]) == 1
                assert stats["errors_by_topic"][0]["topic_id"] == "teste-sprint4"
                assert stats["errors_by_topic"][0]["errors"] == 1

                print("[OK] Estatisticas corretas")

                print("\n=== RESULTADOS ===")
                print("Total de tentativas:", stats["total_attempts"])
                print("Acertos:", stats["correct_count"])
                print("Erros:", stats["incorrect_count"])
                print("Taxa de acerto:", stats["accuracy_rate"], "%")
                print("Erros por topico:", stats["errors_by_topic"])

        finally:
            engine.dispose()

        print("\n=== TODOS OS TESTES PASSARAM ===")


if __name__ == "__main__":
    testar_persistencia()
