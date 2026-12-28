# Tareas del Proyecto - ProyectoWebLavadoras

Roadmap de implementación organizado por fases. Se actualiza a medida que se completan tareas.

---

## ✅ Tareas Completadas

### Repositorio de Solicitud
- [x] Crear interfaz `SolicitudRepository` en `domain/repositories/`
- [x] Crear implementación `InMemorySolicitudRepository` en `infrastructure/repositories/` (asigna un id autoincremental cuando llega `id=None`, imitando `IDENTITY`)
- [x] Escribir pruebas del repositorio (9 pruebas, todas pasando)
- [x] Ejecutar y validar todas las pruebas (82/82 passing)

### Repositorio de Servicio
- [x] Crear interfaz `ServicioRepository` en `domain/repositories/`
- [x] Crear implementación `InMemoryServicioRepository` en `infrastructure/repositories/` (también asigna id autoincremental)
- [x] Escribir pruebas del repositorio de Servicio (6 pruebas, todas pasando)

### Casos de uso de Solicitud (Application Layer)
- [x] `CrearSolicitud` - Caso de uso para crear solicitudes (con prueba en `tests/application/test_crear_solicitud.py`)
- [x] `ListarSolicitudes` - Caso de uso para listar solicitudes, con orden cronológico
- [x] **#8** `RechazarSolicitud` - Rechaza solicitudes; lanza `SolicitudNoEncontrada` si no existe y devuelve la solicitud
- [x] **#13** `ConvertirSolicitudEnServicio` - Convierte solicitud en servicio; crea el servicio con `id=None` (lo asigna la base), lanza `SolicitudNoEncontrada` y devuelve el servicio. Con test espía que vigila el `id=None`

### Casos de uso de Servicio (Application Layer)
- [x] `MarcarServicioProximoAIniciar` - PENDIENTE → PROXIMO_A_INICIAR; lanza `ServicioNoEncontrado` y devuelve el servicio
- [x] **#16** `IniciarServicio` - PROXIMO_A_INICIAR → EN_CURSO; lanza `ServicioNoEncontrado` y devuelve el servicio
- [x] **#17** `FinalizarServicio` - EN_CURSO → FINALIZADO; lanza `ServicioNoEncontrado` y devuelve el servicio
- [x] **#15** `MostrarCitasHoy` - Lista servicios del día, de las 00:00 a las 23:59:59 de hoy
- [x] Excepciones de aplicación `SolicitudNoEncontrada` y `ServicioNoEncontrado` en `application/exceptions.py`

### Base de datos (Fase 4)
- [x] Verificar entorno: SQL Server Express (`localhost\SQLEXPRESS`), driver `ODBC Driver 17 for SQL Server` y `pyodbc`
- [x] Crear las bases `LavadorasDB` (real) y `LavadorasTestDB` (pruebas) con las tablas `Solicitud` y `Servicio` (id con `IDENTITY`)
- [x] Guardar las cadenas de conexión en `.env` (`DB_CONNECTION_STRING` y `TEST_DB_CONNECTION_STRING`), ignorado por Git
- [x] **#9** `SqlServerSolicitudRepository` - 5 métodos y 6 pruebas de integración, con método auxiliar `_fila_a_solicitud`
- [x] **#10** `SqlServerServicioRepository` - 6 métodos y 7 pruebas de integración, con método auxiliar `_fila_a_servicio`

### API REST (Fase 5)
- [x] **#5** API con FastAPI en `presentation/api/main.py`, con inyección de dependencias (`Depends`) y tests con `TestClient` usando repositorios en memoria (`tests/presentation/api/test_api_solicitudes.py`):
  - [x] `GET /health`
  - [x] `GET /solicitudes` y `POST /solicitudes` (201, la base asigna el id, la fecha y hora de solicitud salen del reloj en hora de Colombia y la hora final se calcula; 422 con `campo` y `mensaje` si un dato es inválido)
  - [x] `POST /solicitudes/{id}/rechazar` (404 si no existe, 409 si la transición no es válida)
  - [x] `POST /solicitudes/{id}/convertir` (201, devuelve el servicio creado)
  - [x] `POST /servicios/{id}/proximo-a-iniciar`, `/iniciar` y `/finalizar` (404 y 409)
  - [x] `GET /servicios/hoy`
  - [x] Modelos Pydantic de entrada y respuesta en la capa de presentación (`SolicitudEntrada`, `SolicitudRespuesta`, `ServicioRespuesta`)
  - [x] `SolicitudDTO` acepta `id=None`

### Login para tu papá (Fase 6, avance)
- [x] **#1** Entidad `Usuario` (`id`, `nombre_usuario`, `password_hash`); un nombre vacío o solo con espacios lanza `ValueError` (3 pruebas)
- [x] **#2** `UsuarioRepository` en `domain/repositories/` e `InMemoryUsuarioRepository` con `obtener_por_nombre` y `guardar` (id autoincremental y nombre único, que lanza `ValueError`). 6 pruebas. `obtener_por_id` se dejó fuera a propósito: ningún caso de uso lo necesita
- [x] **#3** Hasheo de contraseñas: interfaz `HasheadorPassword` en `application/interfaces/` y `Argon2Hasheador` en `infrastructure/security/` (librería `argon2-cffi`, sin criptografía propia). 5 pruebas
- [x] **#4** Caso de uso `IniciarSesion` y excepción `CredencialesInvalidas` (sin parámetros, mensaje fijo). Usuario inexistente y contraseña mala lanzan exactamente el mismo error. Devuelve el `nombre_usuario`. 3 pruebas con un hasheador falso
- [x] **#5** Tabla `Usuario` con `UNIQUE` en `nombre_usuario` en `LavadorasDB` y `LavadorasTestDB`; `SqlServerUsuarioRepository` (`INSERT`, `UPDATE`, y el `IntegrityError` de la base se traduce al mismo `ValueError` que lanza el repositorio en memoria). 4 pruebas de integración: guardar y recuperar, nombre inexistente, nombre repetido y actualización sin duplicar
- [x] **#5** Caso de uso `CrearUsuario` (devuelve el `nombre_usuario`; contraseña vacía lanza `ValueError`) con su test del caso feliz
- [x] **#5** Script `scripts/crear_usuario_papa.py` que crea el usuario de tu papá: lee la cadena de conexión (`DB_CONNECTION_STRING`) y la contraseña (`USUARIO_PAPA_PASSWORD`) de variables de entorno, así la contraseña no queda en el código ni en Git. Termina con `sys.exit(1)` si falta alguna variable o si `CrearUsuario` lanza `ValueError`. Usa `Argon2Hasheador` y `SqlServerUsuarioRepository`. Se ejecuta desde la raíz con `python -m scripts.crear_usuario_papa`, con las variables definidas en la terminal (Python no lee el `.env` solo). Ya se corrió contra `LavadorasDB`
- [x] **#6** Sesión con cookie firmada en la API (solo el `nombre_usuario` adentro): `POST /login` fija la cookie con vencimiento, `POST /logout` la elimina, la clave secreta de la sesión vive en `.env`, y hay tests de cookie al entrar bien y nada al entrar mal. Comprobado con la API corriendo: la cookie aparece al iniciar sesión y desaparece al cerrarla
- [x] Mutation testing manual aplicado a `Usuario`, `InMemoryUsuarioRepository`, `Argon2Hasheador`, `IniciarSesion`, `LimitadorIntentosEnMemoria` y al repositorio SQL
- [x] **#8** Límite de intentos de login por IP (en memoria, un solo worker):
  - [x] Interfaz `LimitadorIntentos` en `application/interfaces/` (`esta_bloqueada`, `registrar_fallo`, `reiniciar`) y excepción `DemasiadosIntentos`
  - [x] `IniciarSesion` recibe el limitador y una `clave` (la IP): revisa el bloqueo antes de verificar la contraseña, registra el fallo y reinicia el contador con un login correcto
  - [x] `LimitadorIntentosEnMemoria` en `infrastructure/security/`, con `limite`, `espera` y reloj inyectado (un callable; en producción `time.monotonic`)
  - [x] `POST /login` pasa `request.client.host` como clave y responde 429 al estar bloqueado; `obtener_limitador` con `lru_cache` devuelve siempre la misma instancia (5 intentos, 900 s de espera)
  - [x] Tests: `LimitadorFalso` y `RelojFalso` en `tests/application/fakes.py` (bloqueo, reinicio, aislamiento por IP, espera de 899 y 900 s), 5 pruebas de la clase real y 3 de la API (200, 401 y 429) en `test_login_api.py`
  - [x] Mutaciones manuales: quitar el bloqueo, quitar el reinicio, `>=` por `>` y quitar el `except DemasiadosIntentos`
  - [x] Comprobado a mano con la API corriendo: el sexto intento devuelve 429

## Tarea 7: Proteger endpoints del panel 

- [x] Dependencia `exigir_sesion`: lee la cookie `session`, verifica firma y vigencia (`max_age`) y responde 401 si falta, es inválida o venció.
- [x] Aplicada a: listar solicitudes, rechazar, convertir, proximo-a-iniciar, iniciar, finalizar y `GET /servicios/hoy`.
- [x] Públicos: `POST /solicitudes` y `GET /health`.
- [x] Tests de 401 sin sesión para cada endpoint protegido (`test_proteccion_endpoints.py`).
- [x] Tests de cookie inválida y cookie vencida.
- [x] Tests de endpoints públicos (200 y 201 sin sesión).
- [x] Tests existentes de la API actualizados para enviar cookie de sesión real.
- [x] Pruebas de mutación: quitar `dependencies`, cambiar el `except` y quitar `max_age` ponen tests en rojo.

**Pendiente / opcional:** mover `CLAVE_DE_PRUEBA` y la cookie válida a un `conftest.py` compartido; agrupar rutas protegidas con `APIRouter(dependencies=[...])`.

### Datos del cliente en la solicitud (Formulario, #1)
- [x] `nombre_cliente` y `telefono_cliente` en `Solicitud`, `SolicitudDTO` y `CrearSolicitud`
- [x] Columnas `nombre_cliente NVARCHAR(200) NULL` y `telefono_cliente VARCHAR(10) NULL` en las bases; las solicitudes anteriores quedan en `NULL`
- [x] `SqlServerSolicitudRepository`: `INSERT`, `UPDATE`, `SELECT` y `_fila_a_solicitud`, con pruebas de integración
- [x] `Solicitud.nueva` valida que no vengan vacíos y que el teléfono sea un celular colombiano; acepta espacios, guiones y `+57`, y guarda 10 dígitos
- [x] Excepción `DatoSolicitudInvalido` (hereda de `ValueError`); `POST /solicitudes` responde 422 con `campo` y `mensaje`
- [x] Modelos de la API y tests actualizados (163 pasando)
- [x] `POST` válido comprobado contra SQL Server real

### Validaciones de longitud y fecha (Formulario, #2)
- [x] `problema` de 10 a 500 y `nombre_cliente` de 2 a 200, sin espacios en los extremos y contando como `NVARCHAR` (unidades UTF-16)
- [x] La fecha no puede ser pasada; hoy solo vale si `hora_inicial` es posterior a la hora actual; se rechaza una hora con zona horaria
- [x] "Hoy" se calcula en `America/Bogota`, con reloj inyectado en `CrearSolicitud` (`obtener_reloj` en la API); `tzdata` en `requirements.txt`
- [x] `fecha_solicitada` y `hora_solicitada` las calcula `Solicitud.nueva`; salieron de `SolicitudDTO`
- [x] El error de horario ahora es `DatoSolicitudInvalido` con `campo`
- [x] `DatoSolicitudInvalido` movida a `domain/exceptions.py` (`application/exceptions.py` la reexporta)
- [x] Tests con reloj fijo (`tests/presentation/api/conftest.py`); 185 pasando
- [x] Comprobado contra SQL Server real: guarda con estado `ENVIADA` y la hora final calculada

### Página del formulario (Formulario, #3)
- [x] Página servida por la propia API: `GET /solicitar` devuelve `api/web/solicitar.html`, y `solicitar.js` y `estilos.css` salen de `/static`
- [x] Confirmación al enviar, mensajes de error claros junto a cada campo y diseño pensado para el celular
- [x] `POST /solicitudes` recibe `tipo_electrodomestico` y `tipo_servicio` (enums `TipoElectrodomestico` y `CategoriaServicio`; el cliente elige reparación o mantenimiento) en vez de los ids; `id_electrodomestico` e `id_tipo_servicio` quedan nullable
- [x] `SolicitudRespuesta` ahora devuelve `nombre_cliente` y `telefono_cliente`
- [x] Tests de la página en `tests/presentation/api/test_pagina_solicitar.py` (`/solicitar` y los tres archivos estáticos)

### Protección del formulario público (Formulario, #4)
- [x] Límite de envíos por IP en `POST /solicitudes`, con un limitador en memoria separado del de login; responde 429 con `Retry-After`. Los errores 422 no cuentan
- [x] Campo trampa (honeypot) `sitio_web` en `SolicitudEntrada`: si llega con contenido, no se guarda nada y se responde como si todo hubiera salido bien
- [x] En el HTML, el campo está fuera de pantalla, sin autocompletado y oculto a lectores de pantalla; `solicitar.js` muestra un mensaje claro para el 429 sin perder lo escrito
- [x] Tests del límite (pasa el envío N, falla el N+1, otra IP no se afecta, vuelve a funcionar con el tiempo) y del honeypot; los tests existentes sobrescriben el limitador

---

## ⏳ Tareas Pendientes
### 📝 Formulario del cliente
- [ ] **#5** Aviso de datos personales en el formulario, diciendo para qué se usan el nombre y el teléfono
- [ ] **#6** Tests: el formulario envía bien, rechaza datos inválidos y la solicitud queda guardada

### 🕖 Horario de agendamiento
- [x] `Solicitud` rechaza con `DatoSolicitudInvalido` una `hora_inicial` fuera de 7:00-15:00, ambos bordes incluidos (tests de 6:59 y 15:01)
- [x] Tests de los bordes que aceptan: 7:00 y 15:00 (parametrizado, verificado con mutación de cada `<=` por `<`)
- [x] `POST /solicitudes` traduce ese error a `422` con `campo` y `mensaje`, con test en la API (hora 6:59)
- [x] Revisar `LavadorasDB`: la consulta de solicitudes con `hora_inicial` fuera de 7:00-15:00 devolvió 0 filas, así que leer de la base no lanza el error del horario
- [x] `hora_final` ya no la manda el cliente: se quitó de `SolicitudEntrada` y de `SolicitudDTO`, y `Solicitud` la calcula como `hora_inicial` + `DURACION_ESTIMADA_MINUTOS` (60). Test que fija 8:00 → 9:00. `SolicitudRespuesta` sigue devolviéndola. La columna `hora_final` de SQL Server se conserva y guarda el valor calculado
- [ ] Verificar con mutación (`+` por `-`) que el test de `hora_final` falla, y proteger el borde de las 15:00 (termina a las 16:00)
- [ ] Test en la API que compruebe que el `201` devuelve la `hora_final` calculada
- [ ] Validar el horario también en el formulario, solo como ayuda visual

### 🧭 Decisiones pendientes
- ~~Cómo se llena el electrodoméstico y el tipo de servicio~~: **resuelto** (enums `TipoElectrodomestico` y `CategoriaServicio`; el cliente los elige en el formulario)
- ~~Horario permitido~~: **resuelto** (`hora_inicial` entre 7:00 y 15:00, ambos incluidos; el servicio dura 60 min y termina a las 16:00 como máximo). Se valida en la entidad y la API responde `422` (ver "Horario de agendamiento")

### 🧹 Pendientes menores
- [x] `SolicitudRespuesta` ahora declara `nombre_cliente` y `telefono_cliente`
- [ ] `SqlServerSolicitudRepository.listar_todas` ordena solo por `hora_solicitada`, sin la fecha
- [ ] Opcional: rellenar nombre y teléfono de las solicitudes antiguas desde `Cliente`
- [x] Escribir `README.md`: qué hace, tecnologías, estructura por capas, instalación, base de datos, variables de entorno, crear el usuario del panel, API, pruebas, endpoints (públicos y con sesión) y decisiones de diseño. Integra el contenido del README viejo que se había borrado en `f21f9b0`
- [ ] Poner descripción y topics al repositorio de GitHub (ya redactados)
- [ ] Hacer público el repositorio (hoy es privado):
  - [x] Confirmar que `.env` nunca entró al historial
  - [x] Buscar secretos en el historial con `findstr`: solo aparecen las cadenas de conexión del README viejo, sin contraseña (`Trusted_Connection`)
  - [ ] Generar una `CLAVE_SECRETA` nueva (la anterior quedó expuesta en una captura)
  - [ ] Agregar `.env.example` y completar `requirements.txt` con versiones fijadas
  - [ ] Probar en un clon nuevo siguiendo solo el README
  - [ ] Elegir licencia
  - [ ] Tras publicar: activar secret scanning, push protection y Dependabot alerts
- [ ] Mover el nombre de usuario de `scripts/crear_usuario_papa.py` a una variable de entorno (`USUARIO_PAPA_NOMBRE`); hoy el nombre real queda público en el código y en el historial

### 🔭 Siguientes pasos posibles
- [ ] Probar la API de punta a punta contra SQL Server real de forma automatizada (hoy sus tests usan repositorios en memoria)
- [ ] Endpoints de consulta que faltan: `GET /solicitudes/{id}`, `GET /servicios/{id}`, filtro por estado
- [x] Decidir enum o tablas con llave foránea: se eligieron enums para el tipo de electrodoméstico y de servicio. Queda pendiente que `id_electrodomestico` sea llave foránea a los electrodomésticos del cliente, si algún día existen

---

## ⚠ Deuda técnica conocida

- `Servicio` usa `datetime.now()` y `MostrarCitasHoy` usa `date.today()`: toman la zona del servidor (en UTC, "hoy" cambia a las 7 p. m. de Colombia) y sus tests dependen de la fecha del sistema.
- En los dos repositorios SQL, los métodos de lectura (`obtener_por_id` y los `listar_*`) usan `with` (que en `pyodbc` no cierra la conexión), mientras `guardar` y `eliminar` usan `try/finally` con `close()`. Unificar el estilo de conexión.
- Los tests de la API usan repositorios en memoria, que no imitan todo SQL Server (por ejemplo, el comportamiento de `IDENTITY` solo se prueba en los tests de integración).
- `CrearSolicitud` y los endpoints no validan que `id_electrodomestico` e `id_tipo_servicio` existan (no hay tablas ni llaves foráneas todavía).
- `InMemoryUsuarioRepository` distingue mayúsculas (`papa` y `Papa` son usuarios distintos) y SQL Server, con su configuración habitual, no. Los dos repositorios se comportan distinto en ese punto.
- `SqlServerUsuarioRepository` traduce cualquier `IntegrityError` a "Ya existe un usuario con ese nombre". Hoy el único motivo posible es el `UNIQUE`, pero si apareciera otra restricción el mensaje sería engañoso.
- Un `UPDATE` sobre un id que no existe no falla ni crea nada en SQL Server; el repositorio en memoria lo crearía.
- `scripts/crear_usuario_papa.py` solo atrapa `ValueError`: si la base no responde o la tabla `Usuario` no existe, el error de `pyodbc` sale sin capturar. El script no tiene pruebas automáticas.
- El límite de intentos cuenta por IP: detrás de un proxy inverso `request.client.host` sería siempre la IP del proxy y bloquearía a todos. Lo mismo aplica al límite de envíos del formulario público.
- El contador del limitador vive en memoria: se pierde al reiniciar y solo funciona con un único worker de uvicorn. `_fallos` crece con cada IP distinta que falla.
- El límite (5) y la espera (900 s) están escritos a mano en `obtener_limitador`; podrían salir de `presentation/configuration.py`.
- `IniciarSesion` devuelve el nombre escrito por quien inicia sesión, no el guardado en la base. Hoy no afecta (la cookie no se usa para autorizar por nombre), pero si se usara, habría que normalizar mayúsculas.
- `Solicitud` tiene atributos públicos: `solicitud.hora_inicial = ...` se salta la validación del horario. Valorar propiedades o inmutabilidad.
- La duración de 60 minutos está repetida: `Servicio.duracion_estimada` y `Solicitud.DURACION_ESTIMADA_MINUTOS`. Unificarlas cuando la duración pase a depender del tipo de servicio; en ese momento el límite de las 15:00 deja de ser fijo.
- Los límites del horario (7:00 y 15:00) están escritos a mano en el constructor de `Solicitud`; se podrían nombrar como constantes.
- La entidad `Solicitud` calcula `hora_final` en el constructor, así que al leer filas de SQL Server se ignora el valor guardado en la columna `hora_final`. Hoy coincide; si la duración cambiara, las filas viejas se reinterpretarían.
- Las validaciones de nombre, teléfono, problema y fecha están en `Solicitud.nueva`; usar el constructor directamente o asignar los atributos se las salta.
- El constructor de `Solicitud` también se ejecuta al leer filas de SQL Server (`_fila_a_solicitud`): una fila guardada con una hora fuera de horario haría fallar la lectura.
- Las solicitudes creadas antes de este cambio guardaron `fecha_solicitada` y `hora_solicitada` en la hora del servidor.

---

## 📊 Progreso General

```
Tests: [N] pasando
Login para tu papá: 8 de 8 puntos completos
Formulario cliente: 4 de 6 puntos
```

### Desglose por capa (las capas originales)

```
Domain:         [██████████] 100% (5/5)
Infrastructure: [██████████] 100% (4/4)
Application:    [██████████] 100% (8/8)
Presentation:   [██████████] 100% (1/1)
```