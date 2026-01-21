import os
from flask import session, redirect, url_for
from flask import (
    Flask,
    render_template,
    request,
    session,
    redirect,
    url_for,
    flash
)
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev_key")



# --- BASE DE DATOS ---
def get_db():
    return sqlite3.connect("database.db")

def crear_tabla():
    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)

    db.commit()
    db.close()

crear_tabla()

def crear_usuario():
    db = get_db()
    cursor = db.cursor()

    password_hash = generate_password_hash("1234")

    cursor.execute(
        "INSERT INTO usuarios (username, password) VALUES (?, ?)",
        ("admin", password_hash)
    )

    db.commit()
    db.close()

# crear_usuario()

# ---------------------

@app.route("/")
def inicio():
    return render_template("index.html")

@app.route("/productos")
def ver_productos():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT id, nombre FROM productos")
    productos = cursor.fetchall()
    db.close()

    return render_template(
        "productos.html",
        productos=productos
    )

@app.route("/nuevo", methods=["GET", "POST"])
def nuevo_producto():

    if "usuario" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        nombre = request.form["nombre"].strip()

        if not nombre:
            flash("El nombre del producto no puede estar vacío.")
            return render_template("formulario.html")

        if len(nombre) < 3:
            flash("El nombre del producto debe tener al menos 3 caracteres.")
            return render_template("formulario.html")

        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO productos (nombre) VALUES (?)",
            (nombre,)
        )
        db.commit()
        db.close()

        flash(f"Producto '{nombre}' añadido correctamente.")
        return redirect(url_for("ver_productos"))

    return render_template("formulario.html")



@app.route("/borrar/<int:id>")
def borrar_producto(id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "DELETE FROM productos WHERE id = ?",
        (id,)
    )
    db.commit()
    db.close()

    return render_template(
        "resultado.html",
        mensaje="Producto eliminado correctamente."
    )

@app.route("/editar/<int:id>", methods=["GET", "POST"])
def editar_producto(id):
    db = get_db()
    cursor = db.cursor()

    if request.method == "POST":
        nuevo_nombre = request.form["nombre"]
        cursor.execute(
            "UPDATE productos SET nombre = ? WHERE id = ?",
            (nuevo_nombre, id)
        )
        db.commit()
        db.close()

        return render_template(
            "resultado.html",
            mensaje="Producto actualizado correctamente."
        )

    cursor.execute(
        "SELECT id, nombre FROM productos WHERE id = ?",
        (id,)
    )
    producto = cursor.fetchone()
    db.close()

    return render_template(
        "editar.html",
        producto=producto
    )
@app.route("/confirmar_borrar/<int:id>")
def confirmar_borrar(id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT id, nombre FROM productos WHERE id = ?",
        (id,)
    )
    producto = cursor.fetchone()
    db.close()

    return render_template(
        "confirmar_borrar.html",
        producto=producto
    )

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()

        if not username or not password:
            flash("Debes completar usuario y contraseña.")
            return render_template("login.html")

        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "SELECT password FROM usuarios WHERE username = ?",
            (username,)
        )
        resultado = cursor.fetchone()
        db.close()
        print("RESULTADO DB:", resultado)
        print("PASSWORD INTRODUCIDA:", password)


        if resultado and check_password_hash(resultado[0], password):
            session["usuario"] = username
            flash("Sesión iniciada correctamente.")
            return redirect(url_for("inicio"))
        else:
            flash("Usuario o contraseña incorrectos.")
            return render_template("login.html")

    return render_template("login.html")



@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run()