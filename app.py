import os

import psycopg2
from flask import Flask, flash, redirect, render_template, request, url_for

app = Flask(__name__, template_folder="templates")
app.secret_key = os.environ.get("SECRET_KEY", "cambiar-esta-clave-en-produccion")


def conectar_db():
    database_url = os.environ.get(
        "DATABASE_URL",
        "postgresql://practica01_mioa_user:q8RJKb14TMCH2v2O6leLN7XmPH47s8fB@dpg-d7b7ks450q8c73b1f7h0-a.oregon-postgres.render.com:5432/practica01_mioa",
    )
    if database_url:
        return psycopg2.connect(database_url, sslmode="require")

    return psycopg2.connect(
        dbname=os.environ.get("DB_NAME", "postgres"),
        user=os.environ.get("DB_USER", "postgres"),
        password=os.environ.get("DB_PASSWORD", "postgres"),
        host=os.environ.get("DB_HOST", "localhost"),
        port=os.environ.get("DB_PORT", "5432"),
        sslmode=os.environ.get("DB_SSLMODE", "require"),
    )


def inicializar_db():
    with conectar_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS personas (
                    id SERIAL PRIMARY KEY,
                    dni VARCHAR(20) NOT NULL,
                    nombre VARCHAR(100) NOT NULL,
                    apellido VARCHAR(100) NOT NULL,
                    direccion TEXT,
                    telefono VARCHAR(20)
                );
                """
            )
        conn.commit()


def crear_persona(dni, nombre, apellido, direccion, telefono):
    with conectar_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO personas (dni, nombre, apellido, direccion, telefono)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (dni, nombre, apellido, direccion, telefono),
            )
        conn.commit()


def obtener_registros():
    with conectar_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, dni, nombre, apellido, direccion, telefono
                FROM personas
                ORDER BY apellido, nombre, id
                """
            )
            return cursor.fetchall()


def eliminar_por_id(persona_id):
    with conectar_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM personas WHERE id = %s", (persona_id,))
        conn.commit()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/registrar", methods=["POST"])
def registrar():
    dni = request.form.get("dni", "").strip()
    nombre = request.form.get("nombre", "").strip()
    apellido = request.form.get("apellido", "").strip()
    direccion = request.form.get("direccion", "").strip()
    telefono = request.form.get("telefono", "").strip()

    if not dni or not nombre or not apellido:
        flash("DNI, nombre y apellido son obligatorios.", "error")
        return redirect(url_for("index"))

    crear_persona(dni, nombre, apellido, direccion, telefono)
    flash("Registro exitoso.", "ok")
    return redirect(url_for("index"))


@app.route("/administrar")
def administrar():
    registros = obtener_registros()
    return render_template("administrar.html", registros=registros)


@app.route("/eliminar/<int:persona_id>", methods=["POST"])
def eliminar_registro(persona_id):
    eliminar_por_id(persona_id)
    flash("Registro eliminado correctamente.", "ok")
    return redirect(url_for("administrar"))


if __name__ == "__main__":
    inicializar_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
