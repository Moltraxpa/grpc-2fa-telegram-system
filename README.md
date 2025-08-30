# Sistema de Doble Autenticación con gRPC y Telegram

Un sistema de autenticación seguro que implementa doble factor de autenticación utilizando gRPC con SSL/TLS y notificaciones vía Telegram.

## 🚀 Características

- **Autenticación JWT**: Sistema de tokens con tiempo de expiración configurable
- **Doble Factor de Autenticación (2FA)**: Verificación mediante códigos enviados por Telegram
- **Comunicación Segura**: Implementación con gRPC sobre SSL/TLS
- **Streaming bidireccional**: Intercambio de datos en tiempo real
- **Gestión de sesiones**: Control automático de expiración de tokens

## 📋 Requisitos

- Python 3.7+
- Certificados SSL (incluidos: `server.crt`, `server.key`)
- Bot de Telegram configurado
- Dependencias de Python (ver `requirements.txt`)

## 🛠️ Instalación

1. **Clonar el repositorio**
   ```bash
   git clone <url-del-repositorio>
   cd prac5
   ```

2. **Instalar dependencias**
   ```bash
   pip install grpcio grpcio-tools pyjwt requests
   ```

3. **Configurar variables de entorno**
   - Editar `Variables_Entorno/Telegram_variables.py`
   - Configurar tu TOKEN de bot de Telegram y CHAT_ID

4. **Generar archivos Protocol Buffers** (si es necesario)
   ```bash
   python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. Protos/login.proto
   ```

## ⚙️ Configuración

### Bot de Telegram

1. Crear un bot con [@BotFather](https://t.me/botfather)
2. Obtener el token del bot
3. Obtener tu CHAT_ID enviando un mensaje al bot y consultando la API

### Certificados SSL

Los certificados `server.crt` y `server.key` están incluidos para desarrollo. Para producción, genera nuevos certificados:

```bash
openssl req -x509 -newkey rsa:4096 -keyout server.key -out server.crt -days 365 -nodes -config san.cnf
```

## 🚀 Uso

### Iniciar el servidor

```bash
python servidor.py
```

El servidor se ejecutará en el puerto `50051` con SSL habilitado.

### Ejecutar el cliente

```bash
python cliente.py
```

### Flujo de autenticación

1. **Login inicial**: Ingresa usuario y contraseña
2. **Verificación 2FA**: Se genera un código aleatorio cada 10 segundos
3. **Notificación Telegram**: El código se envía automáticamente a tu chat
4. **Confirmación**: Ingresa el código recibido para completar la autenticación
5. **Sesión activa**: Una vez verificado, tendrás acceso a los servicios

## 📂 Estructura del proyecto

```
├── servidor.py              # Servidor gRPC principal
├── cliente.py               # Cliente de ejemplo
├── datos.json              # Base de datos de usuarios (desarrollo)
├── login_pb2.py            # Clases generadas de Protocol Buffers
├── login_pb2_grpc.py       # Servicios gRPC generados
├── server.crt              # Certificado SSL
├── server.key              # Clave privada SSL
├── san.cnf                 # Configuración para certificados
├── Protos/
│   └── login.proto         # Definición de servicios gRPC
├── Variables_Entorno/
│   └── Telegram_variables.py  # Configuración de Telegram
└── Connection/
    ├── connectionTelegram.py   # Módulos de conexión adicionales
    └── second_connection_telegram.py
```

## 🔧 Servicios gRPC

### ServicioLogin
- **Login**: Autenticación inicial con usuario/contraseña

### Autentificacion
- **ObtenerNumeroAleatorio**: Streaming bidireccional para 2FA

### EnvioMessage
- **EnviarMensaje**: Verificación de token en segundo plano

## 🔐 Seguridad

- **JWT Tokens**: Expiración automática (30 segundos por defecto)
- **SSL/TLS**: Comunicación cifrada
- **Validación de tokens**: Middleware de autenticación en todos los servicios protegidos
- **2FA**: Códigos de verificación únicos por sesión

## 👥 Usuarios de prueba

Los siguientes usuarios están disponibles para testing:

- `usuario1@ups.com` : `1234`
- `usuario2@ups.com` : `1234`
- `usuario3@ups.com` : `1234`
- `usuario4@ups.com` : `1234`
- `usuario5@ups.com` : `1234`

## ⚠️ Consideraciones de seguridad

- Los certificados incluidos son para desarrollo únicamente
- Cambiar la `SECRET_KEY` en producción
- Configurar variables de entorno apropiadas
- No compartir tokens de Telegram en repositorios públicos

## 📝 Notas de desarrollo

- El tiempo de expiración del token puede ajustarse en `servidor.py`
- Los números aleatorios se generan cada 10 segundos
- La verificación de token se ejecuta en segundo plano cada 5 segundos

