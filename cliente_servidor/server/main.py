from fastapi import FastAPI, HTTPException, UploadFile, File, Depends, Request
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel
import json
import os
import time
from datetime import datetime
from markitdown import MarkItDown

app = FastAPI(title="MarkItDown API - TUIA")
security = HTTPBasic()
md_converter = MarkItDown()

DB_PATH = "../data/metadata.json"
FILES_DIR = "../data/files"

# Asegurar que el directorio de archivos exista
os.makedirs(FILES_DIR, exist_ok=True)

# 1. Autenticación Básica
def verify_credentials(credentials: HTTPBasicCredentials = Depends(security)):
    # Credenciales hardcodeadas para el TP (usuario: admin, clave: tuia2026)
    if credentials.username != "admin" or credentials.password != "tuia2026":
        raise HTTPException(
            status_code=401,
            detail="Credenciales incorrectas",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username

# 2. Rate Limiting (Límite de 5 peticiones por segundo por IP)
rate_limit_records = {}

def rate_limiter(request: Request):
    client_ip = request.client.host
    current_time = time.time()
    
    if client_ip not in rate_limit_records:
        rate_limit_records[client_ip] = []
        
    # Filtrar peticiones de hace más de 1 segundo
    rate_limit_records[client_ip] = [t for t in rate_limit_records[client_ip] if current_time - t < 1.0]
    
    if len(rate_limit_records[client_ip]) >= 5:
        raise HTTPException(status_code=429, detail="Demasiadas peticiones (Límite: 5 req/s)")
        
    rate_limit_records[client_ip].append(current_time)

# --- FUNCIONES AUXILIARES DE BD ---
def read_db():
    if not os.path.exists(DB_PATH):
        return {"files": []}
    with open(DB_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def write_db(data):
    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

# --- ENDPOINTS ---

@app.get("/files", dependencies=[Depends(rate_limiter)])
def get_all_files():
    """Devuelve qué archivos tengo almacenados."""
    db = read_db()
    return {"total": len(db["files"]), "files": db["files"]}

@app.get("/files/{file_id}", dependencies=[Depends(rate_limiter)])
def get_file(file_id: int):
    """Recupera la metadata de un archivo específico."""
    db = read_db()
    for f in db["files"]:
        if f["id"] == file_id:
            return f
    raise HTTPException(status_code=404, detail="Archivo no encontrado")

# POST protegido con Autenticación Básica
@app.post("/upload", dependencies=[Depends(verify_credentials), Depends(rate_limiter)])
async def upload_and_convert(file: UploadFile = File(...)):
    """Sube un archivo, lo convierte a MD usando MarkItDown y lo registra."""
    db = read_db()
    
    # Generar nuevo ID
    new_id = max([f["id"] for f in db["files"]], default=0) + 1
    
    # Rutas físicas
    original_filepath = os.path.join(FILES_DIR, file.filename)
    md_filename = f"{new_id}_{file.filename}.md"
    md_filepath = os.path.join(FILES_DIR, md_filename)
    
    # 1. Guardar archivo original temporalmente
    content = await file.read()
    with open(original_filepath, "wb") as f:
        f.write(content)
        
    try:
        # 2. Convertir usando MarkItDown de Microsoft
        result = md_converter.convert(original_filepath)
        with open(md_filepath, "w", encoding="utf-8") as f:
            f.write(result.text_content)
        status = "converted"
    except Exception as e:
        status = f"failed: {str(e)}"
        md_filename = ""
    finally:
        # Limpieza: Borrar el archivo original si no quieres guardarlo
        if os.path.exists(original_filepath):
            os.remove(original_filepath)

    # 3. Guardar en JSON
    new_record = {
        "id": new_id,
        "original_name": file.filename,
        "md_name": md_filename,
        "status": status,
        "upload_date": datetime.utcnow().isoformat() + "Z",
        "size_kb": len(content) // 1024
    }
    db["files"].append(new_record)
    write_db(db)
    
    return {"message": "Proceso finalizado", "data": new_record}

@app.put("/files/{file_id}", dependencies=[Depends(rate_limiter)])
def rename_file(file_id: int, new_name: str):
    """Actualiza el nombre del archivo convertido en la base de datos."""
    db = read_db()
    for f in db["files"]:

        if f["id"] == file_id:

            old_md_name = f["md_name"]
            
            if old_md_name:

                old_filepath = os.path.join(FILES_DIR, old_md_name)

                if not new_name.endswith(".md"):

                    new_name += ".md"

                new_filepath = os.path.join(FILES_DIR, new_name)
                
                if os.path.exists(old_filepath):
                    os.rename(old_filepath, new_filepath)

            f["md_name"] = new_name
            write_db(db)
            return {"message": "Nombre actualizado", "file": f}
    raise HTTPException(status_code=404, detail="Archivo no encontrado")

# DELETE protegido con Autenticación Básica
@app.delete("/files/{file_id}", dependencies=[Depends(verify_credentials), Depends(rate_limiter)])
def delete_file(file_id: int):
    """Elimina un archivo físico y su registro."""
    db = read_db()
    file_record = next((f for f in db["files"] if f["id"] == file_id), None)
    
    if not file_record:
        raise HTTPException(status_code=404, detail="Archivo no encontrado")
        
    # Borrar archivo físico
    if file_record["md_name"]:
        md_filepath = os.path.join(FILES_DIR, file_record["md_name"])
        if os.path.exists(md_filepath):
            os.remove(md_filepath)
            
    # Borrar del JSON
    db["files"] = [f for f in db["files"] if f["id"] != file_id]
    write_db(db)
    
    return {"message": f"Archivo {file_id} eliminado exitosamente."}