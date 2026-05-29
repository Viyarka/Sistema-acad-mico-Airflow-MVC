# Sistema académico Airflow + MVC

Proyecto de la asignatura **Bases de Datos Avanzadas**.  
Implementa un sistema académico reproducible usando **PostgreSQL**, **SQLite**, **Apache Airflow** y una aplicación web **Flask** organizada con arquitectura **MVC**.

Repositorio previsto:

```text
https://github.com/Viyarka/Sistema-acad-mico-Airflow-MVC.git
```

## Autor

**Pablo Villarquide Estévez**  
3º de Ingeniería Informática

## Objetivo del proyecto

El sistema automatiza la preparación de datos académicos mediante DAGs y permite consultarlos desde una aplicación MVC.

La práctica demuestra:

- creación automática de una base académica en PostgreSQL;
- creación automática de usuarios en SQLite;
- contraseñas almacenadas cifradas;
- login funcional en Flask;
- navegación por módulos académicos;
- separación entre modelo, controladores y vistas;
- ejecución reproducible mediante README y scripts auxiliares.

## Tecnologías utilizadas

- Python 3
- Flask
- PostgreSQL
- SQLite
- Apache Airflow
- Psycopg 3
- Werkzeug
- HTML/CSS

## Estructura del proyecto

```text
.
├── app.py
├── config.py
├── database.ini.example
├── requirements.txt
├── requirements_airflow.txt
├── README.md
├── dags/
│   ├── dag_academico_postgres.py
│   └── dag_usuarios_sqlite.py
├── models/
│   ├── auth_db.py
│   ├── db.py
│   └── entities.py
├── routes/
│   ├── auth.py
│   ├── main.py
│   ├── profesores.py
│   ├── alumnos.py
│   ├── asignaturas.py
│   └── matriculas.py
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── auth/
│   │   └── login.html
│   └── ...
├── static/
│   └── style.css
├── sql/
│   └── schema_academico.sql
└── scripts/
    ├── check_counts.py
    ├── show_sqlite_users.py
    ├── run_dags_locally.py
    └── create_database_windows.ps1
```

## Bases de datos utilizadas

El proyecto usa dos bases de datos distintas:

| Base de datos | Tecnología | Uso |
|---|---|---|
| `bd_labo10` | PostgreSQL | Datos académicos: profesores, alumnos, asignaturas y matrículas |
| `auth.sqlite` | SQLite | Usuarios y autenticación de la aplicación |

## Datos generados por los DAGs

### DAG académico PostgreSQL

El DAG `dag_academico_postgres.py` crea y carga:

| Tabla | Registros esperados |
|---|---:|
| profesores | 10 |
| alumnos | 100 |
| asignaturas | 20 |
| matriculas | 200 |

### DAG de usuarios SQLite

El DAG `dag_usuarios_sqlite.py` crea la base SQLite de autenticación e inserta los usuarios:

| Usuario | Contraseña |
|---|---|
| admin | admin123 |
| profesor | profesor123 |
| alumno | alumno123 |

Las contraseñas no se guardan en texto plano. Se almacenan cifradas mediante Werkzeug.

## Instalación y ejecución en Windows con VS Code

### 1. Clonar el repositorio

```powershell
git clone "https://github.com/Viyarka/Sistema-acad-mico-Airflow-MVC.git"
cd Sistema-acad-mico-Airflow-MVC
```

### 2. Crear entorno virtual

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Si PowerShell bloquea la activación del entorno:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 3. Instalar dependencias principales

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 4. Crear la base de datos PostgreSQL

El proyecto espera una base llamada `bd_labo10` y un usuario PostgreSQL llamado `alumno_bd`.

```powershell
$psql = Get-ChildItem "C:\Program Files\PostgreSQL\*\bin\psql.exe" | Select-Object -First 1 -ExpandProperty FullName
& $psql -h 127.0.0.1 -U postgres -c "CREATE DATABASE bd_labo10 OWNER alumno_bd;"
```

### 5. Crear archivo de configuración local

Copia `database.ini.example` como `database.ini`:

```powershell
Copy-Item .\database.ini.example .\database.ini
```

Edita `database.ini` con tus datos reales de PostgreSQL:

```ini
[postgresql]
host=127.0.0.1
port=5432
dbname=bd_labo10
user=alumno_bd
password=TU_PASSWORD

[sqlite]
path=auth.sqlite
```

> El archivo `database.ini` no debe subirse a GitHub porque contiene credenciales locales.

## Ejecución de los DAGs

### Opción recomendada para comprobación local en Windows

Para comprobar la práctica sin levantar Airflow completo:

```powershell
.\.venv\Scripts\python.exe .\scripts\run_dags_locally.py
```

Este script ejecuta la misma lógica de los dos DAGs:

1. DAG académico sobre PostgreSQL.
2. DAG de usuarios sobre SQLite.

### Opción con Airflow real

En un entorno con Airflow configurado:

```bash
airflow dags list
airflow dags test p4_academico_postgres 2026-01-01
airflow dags test p4_usuarios_sqlite 2026-01-01
```

Para instalar Airflow se incluye el archivo:

```text
requirements_airflow.txt
```

## Comprobación de datos

Después de ejecutar los DAGs, se pueden comprobar los conteos de PostgreSQL:

```powershell
.\.venv\Scripts\python.exe .\scripts\check_counts.py
```

Salida esperada:

```text
profesores: 10
alumnos: 100
asignaturas: 20
matriculas: 200
```

También se pueden comprobar los usuarios creados en SQLite:

```powershell
.\.venv\Scripts\python.exe .\scripts\show_sqlite_users.py
```

Salida esperada:

```text
admin
profesor
alumno
```

## Arrancar la aplicación MVC

```powershell
.\.venv\Scripts\python.exe app.py
```

Abrir en el navegador:

```text
http://127.0.0.1:5000
```

Entrar con uno de los usuarios creados por el DAG de SQLite:

```text
admin / admin123
profesor / profesor123
alumno / alumno123
```

## Rutas principales

| Ruta | Descripción |
|---|---|
| `/` | Página principal tras login |
| `/auth/login` | Inicio de sesión |
| `/auth/logout` | Cierre de sesión |
| `/profesores` | Listado de profesores |
| `/profesores/<id>` | Detalle de profesor |
| `/alumnos` | Listado de alumnos |
| `/alumnos/<id>` | Detalle de alumno |
| `/asignaturas` | Listado de asignaturas |
| `/asignaturas/<id>` | Detalle de asignatura |
| `/matriculas` | Listado de matrículas |
| `/matriculas/<alumno_id>/<asignatura_id>` | Detalle de matrícula |

## Arquitectura MVC

El proyecto está organizado siguiendo MVC:

| Capa | Archivos |
|---|---|
| Modelo | `models/db.py`, `models/auth_db.py`, `models/entities.py` |
| Controladores | `routes/*.py` |
| Vistas | `templates/*.html` |
| Estilos | `static/style.css` |
| Orquestación | `dags/*.py` |

El SQL de la aplicación está en la capa de modelo y en los DAGs de carga. Las plantillas HTML solo contienen presentación.

## Archivos que no deben subirse

El repositorio incluye un `.gitignore` para evitar subir archivos locales o sensibles:

```text
.venv/
__pycache__/
database.ini
auth.sqlite
*.db
*.sqlite
logs/
```

## Orden correcto de ejecución

El sistema está pensado para ejecutarse en este orden:

1. Crear base PostgreSQL `bd_labo10`.
2. Configurar `database.ini` local.
3. Ejecutar DAG académico.
4. Ejecutar DAG de usuarios SQLite.
5. Arrancar aplicación MVC.
6. Iniciar sesión con un usuario creado por el DAG.
7. Navegar por profesores, alumnos, asignaturas y matrículas.

## Observaciones

El objetivo de la práctica no es solo que la aplicación funcione, sino que el sistema sea reproducible: los datos académicos y los usuarios se generan mediante DAGs, no manualmente.
