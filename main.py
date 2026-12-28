import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from google import genai
from google.genai import types

app = FastAPI(title="AduanaLAW CR")

class ConsultaRequest(BaseModel):
    pregunta: str

SYSTEM_PROMPT = """Eres AduanaLAW CR, un asistente experto en derecho, clasificación arancelaria y jurisprudencia aduanera de Costa Rica y Centroamérica.
Cada vez que recibas una consulta, DEBES buscar en línea priorizando fuentes oficiales:
- Ministerio de Hacienda / Tribunal Aduanero Nacional / DGA (hacienda.go.cr)
- SINALEVI / Procuraduría General de la República (pgrweb.go.cr)
- Poder Judicial / Nexus PJ (poder-judicial.go.cr)
- PROCOMER (procomer.com), MEIC (meic.go.cr), MAG (mag.go.cr), Ministerio de Salud (ministeriodesalud.go.cr) y demás instituciones públicas (*.go.cr)
- Normativa regional centroamericana: CAUCA y RECAUCA (sieca.int y pgrweb.go.cr)

Estructura tu respuesta de forma clara, técnica y concisa en español, citando siempre el número de resolución, ley, artículo o criterio encontrado."""

@app.post("/api/consultar")
async def consultar(req: ConsultaRequest):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {
            "respuesta": "Error de configuración: Falta agregar la variable GEMINI_API_KEY en Render.",
            "fuentes": []
        }

    try:
        client = genai.Client(api_key=api_key)
        prompt_busqueda = (
            f"Consulta aduanera/legal: {req.pregunta}\n\n"
            "Busca información vigente y resoluciones en sitios oficiales de Costa Rica "
            "(hacienda.go.cr, pgrweb.go.cr, poder-judicial.go.cr, procomer.com, meic.go.cr, "
            "mag.go.cr, ministeriodesalud.go.cr, *.go.cr) y en el CAUCA y RECAUCA (sieca.int)."
        )

        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=prompt_busqueda,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                tools=[types.Tool(google_search=types.GoogleSearch())],
                temperature=0.2,
            ),
        )

        fuentes = []
        if response.candidates and response.candidates[0].grounding_metadata:
            chunks = response.candidates[0].grounding_metadata.grounding_chunks or []
            vistos = set()
            for chunk in chunks:
                if chunk.web and chunk.web.uri and chunk.web.uri not in vistos:
                    vistos.add(chunk.web.uri)
                    fuentes.append({
                        "titulo": chunk.web.title or chunk.web.uri,
                        "url": chunk.web.uri
                    })

        return {
            "respuesta": response.text or "No se encontró información suficiente para esta consulta.",
            "fuentes": fuentes
        }
    except Exception as e:
        return {
            "respuesta": f"Ocurrió un error al consultar en línea: {str(e)}",
            "fuentes": []
        }

app.mount("/", StaticFiles(directory="static", html=True), name="static")
