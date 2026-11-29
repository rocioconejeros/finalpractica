# finalpractica
API Rest para red social minimalista
# API REST para red social minimalista

Trabajo final de Práctica Profesionalizante I (Instituto Técnico Superior Córdoba, Tecnicatura Superior en Desarrollo de Software).

API hecha con FastAPI y SQLModel (SQLite) que administra usuarios, posts, likes, follows y feed, con autenticación mediante JWT.

# Funcionalidades

- **Autenticación:** registro, login con token JWT y consulta del usuario actual.
- **Posts:** alta, lectura, edición y borrado. Solo el autor o un administrador puede editar o borrar.
- **Likes:** dar y quitar like (idempotente), con conteo por post.
- **Follows:** seguir y dejar de seguir, listas de seguidores y seguidos, y perfil con contadores.
- **Feed:** posts de las personas que seguís, en una sola consulta.

## Instalación y ejecución

Requiere Python 3.12 o superior y [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run fastapi dev app/main.py
```

Luego abrí http://127.0.0.1:8000/docs. Para probar los endpoints protegidos, registrate con `POST /auth/register`, iniciá sesión con el botón **Authorize** y usá tu usuario y contraseña.

Opcional: definí la variable de entorno `SECRET_KEY` con una clave propia para firmar los tokens.

## Tests

```bash
uv run pytest app -q
```

## Endpoints

| Método | Ruta | Descripción |
| --- | --- | --- |
| POST | `/auth/register` | Registra un usuario |
| POST | `/auth/login` | Devuelve un token JWT |
| GET | `/auth/me` | Usuario autenticado |
| GET | `/users/{id}` | Perfil con contadores de seguidores |
| GET | `/users/{id}/posts` | Posts del usuario |
| GET | `/users/{id}/likes` | Posts que le gustaron al usuario |
| PUT / DELETE | `/users/{id}/follow` | Seguir / dejar de seguir |
| GET | `/users/{id}/followers` | Quiénes lo siguen |
| GET | `/users/{id}/following` | A quiénes sigue |
| GET / POST | `/posts` | Lista de posts y alta |
| GET / PATCH / DELETE | `/posts/{id}` | Detalle, edición y borrado |
| PUT / DELETE | `/posts/{id}/like` | Dar / quitar like |
| GET | `/posts/{id}/likes` | Usuarios que dieron like |
| GET | `/feed` | Posts de las personas seguidas |

## Estructura

```
app/
  main.py          punto de entrada
  database.py      motor y sesión
  models.py        tablas y schemas
  security.py      hash de contraseñas y JWT
  dependencies.py  sesión, usuario actual y permisos
  routers/         auth, users, posts, feed
  tests/           pruebas automáticas
```

## Ramas

`feat/auth`, `feat/auth-in-crud`, `feat/like` y `feat/follow`, integradas a `main` mediante merge.