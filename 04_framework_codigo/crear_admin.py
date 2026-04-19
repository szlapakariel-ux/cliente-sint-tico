"""
crear_admin.py — Crea un usuario ADMIN directamente en la BD de Railway.

Uso:
    $env:DATABASE_URL="postgresql://postgres:PASSWORD@metro.proxy.rlwy.net:52287/railway"
    python crear_admin.py
"""
import os
import sys
import uuid
import getpass

try:
    import psycopg2
except ImportError:
    print("❌ Falta psycopg2. Instalalo con:  pip install psycopg2-binary")
    sys.exit(1)

try:
    import bcrypt
except ImportError:
    print("❌ Falta bcrypt. Instalalo con:  pip install bcrypt")
    sys.exit(1)


def hashear_password(password: str) -> str:
    """Genera el hash bcrypt de la contraseña, igual que lo hace el backend."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def main():
    print("=" * 55)
    print("  Crear Admin de Testing — szoluciones")
    print("=" * 55)

    # ── Obtener DATABASE_URL ──────────────────────────────────
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        print("\n❌ No encontré la variable DATABASE_URL.")
        print("   Antes de correr este script ejecutá:")
        print('   $env:DATABASE_URL="postgresql://postgres:TU_PASSWORD@metro.proxy.rlwy.net:52287/railway"')
        sys.exit(1)

    print(f"\n✅ DATABASE_URL detectada (Railway)")

    # ── Pedir datos del nuevo admin ───────────────────────────
    print("\nCompletá los datos del nuevo administrador de testing:\n")

    email = input("  Email       : ").strip()
    if not email:
        email = "admin@test.szoluciones.com"
        print(f"  (usando default: {email})")

    nombre = input("  Nombre      : ").strip()
    if not nombre:
        nombre = "Admin Test"
        print(f"  (usando default: {nombre})")

    while True:
        password = getpass.getpass("  Contraseña  : ")
        if len(password) < 8:
            print("  ⚠️  Mínimo 8 caracteres. Intentá de nuevo.")
            continue
        confirmar = getpass.getpass("  Confirmá    : ")
        if password != confirmar:
            print("  ⚠️  Las contraseñas no coinciden. Intentá de nuevo.")
            continue
        break

    # ── Hashear password ──────────────────────────────────────
    print("\n⏳ Hasheando contraseña...")
    password_hash = hashear_password(password)

    # ── Conectar a Railway ────────────────────────────────────
    print("⏳ Conectando a Railway...")
    try:
        conn = psycopg2.connect(db_url)
        cur = conn.cursor()
        print("✅ Conexión establecida")
    except Exception as e:
        print(f"❌ No se pudo conectar: {e}")
        sys.exit(1)

    # ── Detectar nombre de la tabla de usuarios ───────────────
    cur.execute("""
        SELECT table_name FROM information_schema.tables
        WHERE table_schema = 'public'
        AND table_name IN ('usuario', 'usuarios', 'user', 'users')
        ORDER BY table_name LIMIT 1;
    """)
    tabla_row = cur.fetchone()
    if not tabla_row:
        print("❌ No encontré la tabla de usuarios (buscando: usuario, usuarios, user, users)")
        conn.close()
        sys.exit(1)
    tabla = tabla_row[0]
    print(f"✅ Tabla de usuarios detectada: '{tabla}'")

    # ── Detectar columnas disponibles ─────────────────────────
    cur.execute(f"""
        SELECT column_name FROM information_schema.columns
        WHERE table_name = '{tabla}' AND table_schema = 'public';
    """)
    columnas = {row[0] for row in cur.fetchall()}
    print(f"   Columnas: {sorted(columnas)}")

    # ── Verificar si ya existe ────────────────────────────────
    cur.execute(f"SELECT id FROM {tabla} WHERE email = %s", (email,))
    if cur.fetchone():
        print(f"\n⚠️  Ya existe un usuario con email '{email}'.")
        sobreescribir = input("   ¿Actualizar su rol a ADMIN y cambiar contraseña? (s/N): ").strip().lower()
        if sobreescribir == "s":
            cur.execute(
                f"UPDATE {tabla} SET password_hash = %s, rol = 'ADMIN' WHERE email = %s",
                (password_hash, email)
            )
            conn.commit()
            print(f"\n✅ Usuario '{email}' actualizado a ADMIN.")
        else:
            print("   Sin cambios.")
        conn.close()
        return

    # ── Insertar nuevo admin ──────────────────────────────────
    nuevo_id = str(uuid.uuid4())

    # Construimos el INSERT según las columnas disponibles
    campos = {"id": nuevo_id, "email": email, "rol": "ADMIN"}

    if "nombre" in columnas:
        campos["nombre"] = nombre
    if "name" in columnas:
        campos["name"] = nombre
    if "password_hash" in columnas:
        campos["password_hash"] = password_hash
    elif "hashed_password" in columnas:
        campos["hashed_password"] = password_hash
    elif "password" in columnas:
        campos["password"] = password_hash
    if "is_active" in columnas:
        campos["is_active"] = True
    if "activo" in columnas:
        campos["activo"] = True
    if "whatsapp_id" in columnas:
        campos["whatsapp_id"] = "5490000000000"  # ficticio para admin
    if "telefono" in columnas:
        campos["telefono"] = "+5490000000000"

    keys = ", ".join(campos.keys())
    placeholders = ", ".join(["%s"] * len(campos))
    values = list(campos.values())

    try:
        cur.execute(f"INSERT INTO {tabla} ({keys}) VALUES ({placeholders})", values)
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"\n❌ Error al insertar: {e}")
        print("\n   Columnas disponibles en la tabla:")
        for col in sorted(columnas):
            print(f"     - {col}")
        conn.close()
        sys.exit(1)

    conn.close()

    print(f"""
╔══════════════════════════════════════════════════╗
║  ✅ Admin creado exitosamente                    ║
╠══════════════════════════════════════════════════╣
║  Email    : {email:<38} ║
║  Nombre   : {nombre:<38} ║
║  Rol      : ADMIN                                ║
╚══════════════════════════════════════════════════╝

Usá estas credenciales en el .env del framework:

  ADMIN_EMAIL={email}
  ADMIN_PASSWORD=la que elegiste
""")


if __name__ == "__main__":
    main()
