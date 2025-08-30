import grpc
import login_pb2
import login_pb2_grpc
import requests
from Variables_Entorno.Telegram_variables import TOKEN, CHAT_ID
from grpc import RpcError
import time
import threading

def enviar_confirmacion(token_expirado_event):
    while not token_expirado_event.is_set():
        numero = input("Ingrese el número de confirmación: ")
        if numero.isdigit():
            yield login_pb2.SolicitudNumero(numero_solicitud=int(numero))

def message_telegram(code):
    message = f"""🔐 <b>Código de verificación</b>

Tu código de verificación es: <b>{code}</b>

⚠️ No compartas este código con nadie. Es válido por 15 segundos.
"""

    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = {
        'chat_id': CHAT_ID,
        'text': message,
        'parse_mode': 'HTML'
    }

    requests.post(url, data=payload)
    
def verificacion_token(stub3, metadata, token_expirado_event):
    try:
        while not token_expirado_event.is_set():        
            stub3.EnviarMensaje(login_pb2.Empty(), metadata=metadata)
            time.sleep(5)
    except RpcError as e:
        if e.code() == grpc.StatusCode.UNAUTHENTICATED:
            print("⚠️ Token expirado en segundo plano. Cerrando sesión...")
            token_expirado_event.set()
        else:
            print(f"Error inesperado en verificación de token: {e}")
            token_expirado_event.set()

def main():
    with open('server.crt', 'rb') as f:
        trusted_certs = f.read()
    credentials = grpc.ssl_channel_credentials(root_certificates=trusted_certs)
    canal = grpc.secure_channel('172.17.44.183:50051', credentials)
    stub = login_pb2_grpc.ServicioLoginStub(canal)
    stub2 = login_pb2_grpc.AutentificacionStub(canal)
    stub3 = login_pb2_grpc.EnvioMessageStub(canal)
    while True:
        usuario = input("Usuario: ")
        contrasena = input("Contraseña: ")

        respuesta = stub.Login(login_pb2.SolicitudLogin(usuario=usuario, contrasena=contrasena))

        if respuesta.exito:
            print("¡Bienvenido!")
            token = respuesta.token
            metadata = (('authorization', f'Bearer {token}'),)
            token_expirado_event = threading.Event()

            verificacion_token_hilo = threading.Thread(
                target=verificacion_token,
                args=(stub3, metadata, token_expirado_event),
                daemon=True
            )
            verificacion_token_hilo.start()

            try:
                for r in stub2.ObtenerNumeroAleatorio(enviar_confirmacion(token_expirado_event), metadata=metadata):
                    if token_expirado_event.is_set():
                        break  # Token expiró en segundo plano
                    message_telegram(r.randomNumero)
                    if r.verificado:
                        print("¡Verificado! Acceso concedido.")
                        break
                while not token_expirado_event.is_set():
                    print("Hola que deseas hacer")
                    time.sleep(5)
            except RpcError as e:
                if e.code() == grpc.StatusCode.UNAUTHENTICATED:
                    print("⚠️ Sesión expirada. Por favor, inicia sesión de nuevo.")
                else:
                    print(f"Error inesperado: {e}")
            finally:
                continue
        else:
            print("Acceso denegado.")

if __name__ == "__main__":
    main()


