# CSV → AWS RDS (PostgreSQL) Loader

Este proyecto contiene un **script mínimo** para cargar un archivo **CSV** a una base de datos **PostgreSQL** en **AWS RDS** de forma rápida y segura usando `COPY`.

---

## ¿Qué hace el script?

- Lee el **header** del CSV para obtener los nombres de columnas.
- Crea la tabla de destino **si no existe**, usando **todas las columnas como `TEXT`** (evita problemas de tipos).
- Inserta los datos con `COPY` (muy rápido) usando el separador que le indiques (por defecto `;`).
- Usa credenciales desde un archivo **`.env`** (sin exportar variables en tu shell).

> Está pensado para cargar datasets “as is” sin mapeos de tipos ni preprocesos.

---

## ¿Para qué sirve?

- Cargar **rápidamente** datos de un CSV a PostgreSQL (RDS/Aurora o cualquier PG).
- Ideal para **ingestas iniciales**, **prototipos** o **pruebas**.
- Si luego necesitás tipos específicos, podés **alterar** la tabla o crear una tabla final a partir de esta staging.

---

## Requisitos

- Python 3.9+
- Paquetes: `psycopg2-binary`, `python-dotenv` (ya listados en `requirements.txt`).
- Acceso a una instancia PostgreSQL (por ejemplo, AWS RDS).

Instalación en un entorno virtual:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Configuración: .env

Creá un archivo .env en la raíz del proyecto a partir de .env.example y completá tus credenciales de RDS

## Comando básico

```bash
python main.py "<ruta_al_csv>" <nombre_tabla> [separador]
```

<ruta_al_csv>: ruta al archivo CSV (absoluta o relativa).
<nombre_tabla>: nombre de la tabla destino a crear/usar.
[separador]: opcional. Por defecto ;. Usá , para CSV estándar.


## Autor
Desarrollado por Diego Lopez Castan

## Licencia
Uso libre para fines educativos y personales.