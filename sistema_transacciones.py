import hashlib
import os
import json
from datetime import datetime
from cryptography.fernet import Fernet


class SistemaTransacciones:

    ADMIN_PASSWORD = "Admin2026!"
    LIMITE_MONTO = 1_000_000
    ARCHIVO = "transacciones.txt"
    AUDITORIA = "auditoria.log"
    BUFFER_MAX = 5

    def __init__(self):
        self.usuarios = {}
        self.buffer = []
        self.intentos_fallidos = 0

        # 🔐 GENERA UNA VEZ TU CLAVE Y PÉGALA AQUÍ
        self.clave = b'T21j5vRhrc0n6JehEp894GOK1vXjtlzQo6kbWEyAz1Y='
        self.cipher = Fernet(self.clave)

        self.cargar_usuarios()

    # =========================
    # LOG
    # =========================
    def log(self, mensaje):
        with open(self.AUDITORIA, "a") as f:
            f.write(f"{datetime.now()} - {mensaje}\n")

    # =========================
    # LOGIN
    # =========================
    def autenticar_admin(self, password):

        if self.intentos_fallidos >= 3:
            return {"success": False, "mensaje": "Sistema bloqueado por seguridad."}

        if password == self.ADMIN_PASSWORD:
            self.intentos_fallidos = 0
            self.log("Login exitoso")
            return {"success": True, "mensaje": "Bienvenido"}
        else:
            self.intentos_fallidos += 1
            return {
                "success": False,
                "mensaje": f"Contraseña incorrecta ({self.intentos_fallidos}/3)"
            }

    # =========================
    # CIFRADO
    # =========================
    def cifrar(self, texto):
        return self.cipher.encrypt(texto.encode()).decode()

    def descifrar(self, token):
        return self.cipher.decrypt(token.encode()).decode()

    # =========================
    # USUARIOS
    # =========================
    def registrar_usuario(self, cedula, nombre, apellido, saldo):

        if cedula in self.usuarios:
            return {"success": False, "mensaje": "Usuario ya existe."}

        self.usuarios[cedula] = {
            "nombre": self.cifrar(nombre),
            "apellido": self.cifrar(apellido),
            "saldo": saldo
        }

        self.guardar_usuarios()
        return {"success": True, "mensaje": "Usuario registrado correctamente."}

    def guardar_usuarios(self):
        with open("usuarios.json", "w") as f:
            json.dump(self.usuarios, f)

    def cargar_usuarios(self):
        if os.path.exists("usuarios.json"):
            with open("usuarios.json", "r") as f:
                self.usuarios = json.load(f)

    # =========================
    # TRANSACCIONES
    # =========================
    def calcular_comision(self, tipo, monto):
        tasas = {1: 0.01, 2: 0.02, 3: 0.03}
        return tasas.get(tipo, 0) * monto

    def registrar_transaccion(self, cedula, tipo, monto):

        if cedula not in self.usuarios:
            return {"success": False, "mensaje": "Usuario no encontrado."}

        if monto <= 0 or monto > self.LIMITE_MONTO:
            return {"success": False, "mensaje": "Monto inválido."}

        usuario = self.usuarios[cedula]
        comision = self.calcular_comision(tipo, monto)

        if tipo in [2, 3]:
            if usuario["saldo"] < monto + comision:
                return {"success": False, "mensaje": "Saldo insuficiente."}
            usuario["saldo"] -= (monto + comision)
        else:
            usuario["saldo"] += monto

        self.guardar_usuarios()

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        base = f"{cedula};{tipo};{monto:.2f};{comision:.2f};{timestamp}"
        hash_tx = hashlib.sha256(base.encode()).hexdigest()

        self.buffer.append(base + ";" + hash_tx)

        if len(self.buffer) >= self.BUFFER_MAX:
            self.volcar_buffer()

        return {"success": True, "mensaje": "Transacción registrada."}

    def volcar_buffer(self):
        with open(self.ARCHIVO, "a") as f:
            for linea in self.buffer:
                f.write(linea + "\n")
        self.buffer.clear()

    # =========================
    # CONSULTAS
    # =========================
    def consultar_saldo(self, cedula):

        if cedula not in self.usuarios:
            return {"success": False, "mensaje": "Usuario no encontrado."}

        usuario = self.usuarios[cedula]

        return {
            "success": True,
            "nombre": self.descifrar(usuario["nombre"]),
            "apellido": self.descifrar(usuario["apellido"]),
            "saldo": usuario["saldo"]
        }

    def listar_usuarios(self):
        lista = []
        for cedula, datos in self.usuarios.items():
            lista.append({
                "cedula": cedula,
                "nombre": self.descifrar(datos["nombre"]),
                "apellido": self.descifrar(datos["apellido"]),
                "saldo": datos["saldo"]
            })
        return lista

    def mostrar_resumen(self):

        if self.buffer:
            self.volcar_buffer()

        if not os.path.exists(self.ARCHIVO):
            return []

        resumen = []

        with open(self.ARCHIVO, "r") as f:
            for linea in f:
                datos = linea.strip().split(";")
                base = ";".join(datos[:5])
                hash_guardado = datos[5]
                hash_calculado = hashlib.sha256(base.encode()).hexdigest()
                estado = "OK" if hash_guardado == hash_calculado else "ALTERADO"

                resumen.append({
                    "cedula": datos[0],
                    "tipo": datos[1],
                    "monto": datos[2],
                    "comision": datos[3],
                    "timestamp": datos[4],
                    "estado": estado
                })

        return resumen

    def ver_buffer(self):
        return self.buffer