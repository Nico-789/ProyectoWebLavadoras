# ProyectoWebLavadoras

Aplicación web para el negocio familiar de reparación de electrodomésticos (lavadoras, neveras y hornos). Gestiona las **solicitudes** de los clientes, la **agenda de servicios** y un **panel protegido con login**.

El backend está construido en Python con **Clean Architecture** y **DDD**, una API REST con FastAPI y más de 100 pruebas automatizadas con pytest.

## Qué hace

El cliente envía una **solicitud** de reparación. El negocio la revisa y puede **rechazarla** o **convertirla en un servicio** agendado.

- Solicitud: `ENVIADA → EN_REVISION → RECHAZADA | CONVERTIDA_EN_SERVICIO`
- Servicio: `PENDIENTE → PROXIMO_A_INICIAR → EN_CURSO → FINALIZADO`
- Horario de agendamiento: la hora de inicio de una solicitud debe estar entre las 7:00 y las 15:00, ambas incluidas. El servicio dura 60 minutos, así que termina a las 16:00 como máximo. Fuera de ese rango, la entidad lanza un error.

Las transiciones inválidas (por ejemplo, iniciar un servicio que sigue pendiente) lanzan un error que la API traduce a `409 Conflict`.

El panel requiere iniciar sesión. La sesión se guarda en una cookie firmada con vencimiento, las contraseñas se guardan con Argon2 y los intentos fallidos de login se limitan por IP.

## Tecnologías

- Python 3.13
- FastAPI y Uvicorn (API REST)
- SQL Server Express con `pyodbc`
- `argon2-cffi` (hasheo de contraseñas) e `itsdangerous` (cookie de sesión firmada)
- pytest, `TestClient` de FastAPI y `httpx` (pruebas)

## Estructura del proyecto

```
domain/
  entities/        Usuario, Cliente, Electrodomestico, Solicitud, Servicio y TipoServicio, con sus reglas de negocio
  enum/            Estados de solicitud y de servicio
  repositories/    Interfaces de los repositorios
application/
  use_cases/       Un caso de uso por acción (crear, rechazar, convertir, iniciar sesión...)
  interfaces/      Contratos de servicios externos: HasheadorPassword, LimitadorIntentos
  dto/             Objetos de transferencia de datos
  exceptions/      SolicitudNoEncontrada, CredencialesInvalidas, DemasiadosIntentos...
infrastructure/
  repositories/    Implementaciones en memoria y en SQL Server
  security/        Argon2Hasheador
presentation/
  api/main.py      API con FastAPI
scripts/           Tareas de administración, p. ej. crear el usuario del panel
tests/             Pruebas unitarias, de integración y de la API (espejo del código)
```

La regla de dependencias apunta hacia adentro: `domain` no conoce a nadie, `application` solo conoce a `domain`, e `infrastructure` y `presentation` dependen de las capas internas. Por eso los casos de uso reciben sus dependencias por constructor, y las pruebas usan repositorios en memoria y dobles de prueba (`HasheadorFalso`, `LimitadorFalso`, `RelojFalso`) en vez de la base real.

## Cómo correrlo

### 1. Requisitos

- Python 3.13
- SQL Server Express (instancia `localhost\SQLEXPRESS`)
- [ODBC Driver 17 for SQL Server](https://learn.microsoft.com/es-es/sql/connect/odbc/download-odbc-driver-for-sql-server)

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Base de datos

Crea dos bases: `LavadorasDB` (la real) y `LavadorasTestDB` (solo para pruebas de integración). En cada una crea las tablas `Usuario`, `Solicitud` y `Servicio`, con `id INT IDENTITY(1,1) PRIMARY KEY`. En `Usuario`, la columna `nombre_usuario` es `UNIQUE`. Los estados se guardan como texto.

### 3. Variables de entorno

Copia `.env.example` a `.env` en la raíz y completa los valores. `.env` está en `.gitignore` y nunca se sube.

| Variable | Descripción |
|---|---|
| `DB_CONNECTION_STRING` | Cadena de conexión ODBC a `LavadorasDB` |
| `TEST_DB_CONNECTION_STRING` | Cadena de conexión ODBC a `LavadorasTestDB` |
| `CLAVE_SECRETA` | Clave para firmar la cookie de sesión. Genérala con `python -c "import secrets; print(secrets.token_urlsafe(32))"` |
| `COOKIE_SEGURA` | `true` en producción (cookie solo por HTTPS), `false` en desarrollo local |

Ejemplo de cadena de conexión con autenticación de Windows:

```
DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost\SQLEXPRESS;DATABASE=LavadorasDB;Trusted_Connection=yes;
```

### 4. Crear el usuario del panel

El script lee la cadena de conexión y la contraseña de variables definidas en la terminal; la contraseña no queda en el código, en `.env` ni en Git. Desde la raíz (cmd de Windows):

```bat
set "DB_CONNECTION_STRING=DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost\SQLEXPRESS;DATABASE=LavadorasDB;Trusted_Connection=yes;"
set "USUARIO_PAPA_PASSWORD=<contraseña>"
python -m scripts.crear_usuario_papa
```

### 5. Levantar la API

```powershell
uvicorn presentation.api.main:app --reload
```

La documentación interactiva queda en `http://127.0.0.1:8000/docs`.

### 6. Correr las pruebas

```powershell
pytest
```

Los tests de integración (`tests/infrastructure/test_sql_server_*`) necesitan SQL Server encendido y borran las tablas de `LavadorasTestDB` antes de cada prueba. Nunca tocan la base real.

## Endpoints

| Método | Ruta | Requiere sesión | Qué hace |
|---|---|---|---|
| POST | `/login` | No | Inicia sesión y fija la cookie de sesión |
| POST | `/logout` | No | Cierra sesión y elimina la cookie |
| GET | `/health` | No | Comprobación de estado |
| POST | `/solicitudes` | No | Crea una solicitud (`201`) |
| GET | `/solicitudes` | Sí | Lista las solicitudes |
| POST | `/solicitudes/{id}/rechazar` | Sí | Rechaza una solicitud |
| POST | `/solicitudes/{id}/convertir` | Sí | La convierte en servicio (`201`) |
| POST | `/servicios/{id}/proximo-a-iniciar` | Sí | Servicio: pendiente → próximo a iniciar |
| POST | `/servicios/{id}/iniciar` | Sí | Servicio: próximo a iniciar → en curso |
| POST | `/servicios/{id}/finalizar` | Sí | Servicio: en curso → finalizado |
| GET | `/servicios/hoy` | Sí | Servicios agendados para hoy |

Los endpoints marcados con "Sí" responden `401` si no hay una sesión válida.

Errores: `401` si las credenciales son incorrectas o falta la sesión, `404` si el recurso no existe, `409` si la transición de estado no es válida y `429` tras 5 intentos fallidos de login desde la misma IP (se desbloquea a los 15 minutos).

## Decisiones de diseño

- **Ids generados por la base.** Las entidades nacen con `id=None` y SQL Server los asigna con `IDENTITY`. Los repositorios en memoria imitan ese comportamiento, incluido el `UNIQUE` de `nombre_usuario`.
- **Fecha de solicitud del lado del servidor.** El cliente no manda cuándo se hizo la solicitud; la API la fija al crearla.
- **Horario validado en la entidad.** `Solicitud` rechaza en su constructor una `hora_inicial` fuera de 7:00-15:00, sin importar quién la cree. La regla se prueba en los bordes (6:59 y 15:01).
- **Sin criptografía propia.** El hasheo usa Argon2 detrás de la interfaz `HasheadorPassword`, y la cookie se firma con `itsdangerous`.
- **Mensaje de error genérico en el login.** Un usuario inexistente y una contraseña incorrecta reciben la misma respuesta, para no revelar qué usuarios existen.
- **Pruebas de mutación manuales.** Después de escribir cada prueba se altera el código a propósito para comprobar que la prueba falla cuando debe.
- **Excepciones de aplicación.** Los casos de uso lanzan excepciones propias y la capa de presentación decide el código HTTP.

## Estado del proyecto

El backend y el panel con login están funcionando. Todavía falta la página web del formulario para que el cliente envíe la solicitud: por ahora las solicitudes se crean llamando directamente a `POST /solicitudes`.

El avance y la deuda técnica conocida están en [`TAREAS.md`](TAREAS.md).

## Autor

Nicolás https://github.com/Nico-789/ProyectoWebLavadoras