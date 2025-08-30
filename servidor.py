import grpc
from concurrent import futures
import time
import json
import random
import login_pb2
import login_pb2_grpc
import threading
import queue
import jwt
import datetime

# Cargar usuarios desde datos.json

SECRET_KEY = "clave_secreta"  # Usa una clave secreta fuerte

def validar_token(context):
    """Valida el token JWT recibido en los metadatos gRPC.
    Retorna el payload si es válido, o aborta la llamada si no lo es."""
    token = None
    for key, value in context.invocation_metadata():
        if key == 'authorization':
            token = value.split(' ')[1]  # Quita 'Bearer '
    if not token:
        context.abort(grpc.StatusCode.UNAUTHENTICATED, "Token no proporcionado")

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        context.abort(grpc.StatusCode.UNAUTHENTICATED, "Token expirado")
    except jwt.InvalidTokenError:
        context.abort(grpc.StatusCode.UNAUTHENTICATED, "Token inválido")

class ServicioAutenticacion(login_pb2_grpc.ServicioLoginServicer):
    def Login(self, request, context):
        usuario = request.usuario
        contrasena = request.contrasena
        validacion = usuario in USUARIOS and USUARIOS[usuario] == contrasena
        token = ""
        if validacion:
            payload = {
                "usuario": usuario,
                "exp": datetime.datetime.utcnow() + datetime.timedelta(seconds=30)  # Token válido por 15 segundos
            }
            token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
        return login_pb2.RespuestaLogin(exito=validacion, token=token)
    
class Autentificacion(login_pb2_grpc.AutentificacionServicer):
    def ObtenerNumeroAleatorio(self, request_iterator, context):
        validar_token(context)
        respuestas = queue.Queue()

        def recibir():
            try:
                for req in request_iterator:
                    respuestas.put(req)
            except Exception:
                pass

        threading.Thread(target=recibir, daemon=True).start()
        codigo_verificado = False
        while True:
            if not codigo_verificado:
                numero_aleatorio = random.randint(100000, 999999)
                print(f"Enviando número: {numero_aleatorio}")
                yield login_pb2.RespuestaNumero(randomNumero=numero_aleatorio, verificado=codigo_verificado)
            tiempo_inicio = time.time()
            while time.time() - tiempo_inicio < 10:
                try:
                    req = respuestas.get(timeout=0.1)
                    if req.numero_solicitud == numero_aleatorio:
                        print("¡Verificado! Cerrando conexión.")
                        codigo_verificado = True
                        yield login_pb2.RespuestaNumero(randomNumero=numero_aleatorio, verificado=codigo_verificado)
                        return
                except queue.Empty:
                    continue

class MessageEnvio(login_pb2_grpc.EnvioMessageServicer):
    def EnviarMensaje(self, request, context):
        validar_token(context)
        return login_pb2.RespuestaMensaje(message="Mensaje recibido correctamente.")

def servir():
    with open('server.key', 'rb') as f:
        private_key = f.read()
    with open('server.crt', 'rb') as f:
        certificate_chain = f.read()
    server_credentials = grpc.ssl_server_credentials(
        [(private_key, certificate_chain)]
    )
    servidor = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    login_pb2_grpc.add_ServicioLoginServicer_to_server(ServicioAutenticacion(), servidor)
    login_pb2_grpc.add_AutentificacionServicer_to_server(Autentificacion(), servidor)
    login_pb2_grpc.add_EnvioMessageServicer_to_server(MessageEnvio(), servidor)
    servidor.add_secure_port('[::]:50051',server_credentials)
    servidor.start()
    
    print("Servidor gRPC escuchando en el puerto 50051...")
    servidor.wait_for_termination()

if __name__ == "__main__":
    USUARIOS = {}
with open("datos.json", "r",encoding='utf-8') as f:
    datos = json.load(f)
    for usuario in datos:
        correo = usuario.get("correo")
        contrasena = usuario.get("contraseña")
        USUARIOS[correo] = contrasena
    servir()


