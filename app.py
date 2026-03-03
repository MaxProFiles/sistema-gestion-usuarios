from flask import Flask, request, jsonify, render_template
from sistema_transacciones import SistemaTransacciones

app = Flask(__name__)
sistema = SistemaTransacciones()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/login", methods=["POST"])
def login():
    return jsonify(sistema.autenticar_admin(request.json.get("password")))


@app.route("/registrar_usuario", methods=["POST"])
def registrar_usuario():
    data = request.json
    return jsonify(
        sistema.registrar_usuario(
            data["cedula"],
            data["nombre"],
            data["apellido"],
            float(data["saldo"])
        )
    )


@app.route("/registrar_transaccion", methods=["POST"])
def registrar_transaccion():
    data = request.json
    return jsonify(
        sistema.registrar_transaccion(
            data["cedula"],
            int(data["tipo"]),
            float(data["monto"])
        )
    )


@app.route("/consultar_saldo/<cedula>")
def consultar_saldo(cedula):
    return jsonify(sistema.consultar_saldo(cedula))


@app.route("/listar_usuarios")
def listar_usuarios():
    return jsonify(sistema.listar_usuarios())


@app.route("/resumen")
def resumen():
    return jsonify(sistema.mostrar_resumen())


@app.route("/buffer")
def buffer():
    return jsonify(sistema.ver_buffer())


if __name__ == "__main__":
    app.run(debug=True)