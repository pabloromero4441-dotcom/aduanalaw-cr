from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI(title="AduanaLAW CR - Consultas de Jurisprudencia Aduanera")

class ConsultaRequest(BaseModel):
    pregunta: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/consulta")
def consultar(data: ConsultaRequest):
    pregunta = data.pregunta.strip()
    if not pregunta:
        return {"respuesta": "Por favor, escriba una consulta de jurisprudencia aduanera."}
    return {
        "consulta": pregunta,
        "respuesta": (
            f"Consulta recibida sobre: '{pregunta}'. "
            "La estructura del servidor está funcionando correctamente. "
            "El siguiente paso será conectar tu base de datos o documentos de jurisprudencia "
            "(como resoluciones del Tribunal Aduanero Nacional) para devolver respuestas reales."
        ),
    }

app.mount("/", StaticFiles(directory="static", html=True), name="static")