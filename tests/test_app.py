import os
from app import create_app
from app.extensions import db
from models.pregunta import Pregunta
from models.respuesta import Respuesta
from models.usuario import UsuarioPromedio


def test_health_endpoint():
    app = create_app()
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    client = app.test_client()

    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_modelos_basicos():
    os.environ["DATABASE_URL"] = "sqlite:///:memory:"
    app = create_app()
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"

    with app.app_context():
        db.create_all()
        usuario = UsuarioPromedio(
            id=10,
            email="test_modelos_basicos@example.com",
            contrasena="123",
            nombre="Marcos",
            fechaDeAlta="2026-11-19",
            rango="Estudiante",
        )
        pregunta = Pregunta(
            id=20,
            titulo="Titulo de prueba",
            texto="Texto de prueba",
            fechaDePublicacion="2026-11-19",
            categoria="General",
            autor=usuario,
        )
        respuesta = Respuesta(
            id=30,
            texto="Respuesta de prueba",
            fechaDePublicacion="2026-11-19",
            esAceptada=False,
            autor=usuario,
            pregunta=pregunta,
        )
        respuesta.marcarComoAceptada()

        db.session.add_all([usuario, pregunta, respuesta])
        db.session.commit()

        guardada = db.session.scalars(db.select(Pregunta)).first()
        assert respuesta.esAceptada is True
        assert guardada is not None
        assert guardada.titulo == "Titulo de prueba"
        db.drop_all()
        db.session.remove()

def test_crear_pregunta_endpoint():
    os.environ["DATABASE_URL"] = "sqlite:///:memory:"
    app = create_app()
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    client = app.test_client()

    with app.app_context():
        db.create_all()

        # Pruebo crear una pregunta por POST 
        respuesta_post = client.post(
            "/preguntas",
            json={
                "titulo": "Duda de SQLAlchemy",
                "texto": "Como funciona db.session.commit()?",
                "fechaDePublicacion": "2026-11-27",
                "categoria": "Backend",
            },
        )
        assert respuesta_post.status_code == 201
        datos_creados = respuesta_post.get_json()
        assert datos_creados["titulo"] == "Duda de SQLAlchemy"

        # Pruebo listar todaas las preguntas por GET
        respuesta_get = client.get("/preguntas")
        assert respuesta_get.status_code == 200
        lista_preguntas = respuesta_get.get_json()
        assert len(lista_preguntas) == 1
        assert lista_preguntas[0]["titulo"] == "Duda de SQLAlchemy"

        db.drop_all()
        db.session.remove()