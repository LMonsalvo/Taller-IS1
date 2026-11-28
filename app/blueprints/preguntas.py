from flask import Blueprint, jsonify, request
from app.extensions import db
from models.pregunta import Pregunta

preguntas_blueprint = Blueprint('preguntas', __name__)

@preguntas_blueprint.get("/preguntas")
def get_preguntas():
    # Traigo todas las preguntas
    preguntas = db.session.query(Pregunta).all()

    resultado = []
    for p in preguntas:
        resultado.append({
            "id": p.id,
            "titulo": p.titulo,
            "texto": p.texto,
            "fechaDePublicacion": p.fechaDePublicacion,
            "usuario_id": p.usuario_id,
        })

    return jsonify(resultado)

@preguntas_blueprint.post("/preguntas")
def create_pregunta():
    datos = request.get_json() or {}

    try:
        # Creo una nueva pregunta con los datos recibidos
        nueva_pregunta = Pregunta(
            id=datos.get("id"),
            titulo=datos.get("titulo", ""),
            texto=datos.get("texto", ""),
            fechaDePublicacion=datos.get("fechaDePublicacion"),
            categoria=datos.get("categoria"),
        )
    except ValueError as error:
        # Si hay un error de validación, devuelvo error 400
        return jsonify({"error": str(error)}), 400

    # Agrego la nueva pregunta en la base de datos
    db.session.add(nueva_pregunta)
    db.session.commit()

    return jsonify({
        "id": nueva_pregunta.id,
        "titulo": nueva_pregunta.titulo,
        "texto": nueva_pregunta.texto,
        "fechaDePublicacion": nueva_pregunta.fechaDePublicacion,
        "usuario_id": nueva_pregunta.usuario_id,
    }), 201