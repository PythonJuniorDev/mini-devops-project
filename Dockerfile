# 1. Kies de basisimage met Python
FROM python:3.12-slim

# 2. Stel de werkmap in de container in
WORKDIR /app

# 3. Kopieer de requirements naar de container
COPY requirements.txt .

# 4. Installeer de Python-afhankelijkheden
RUN pip install --no-cache-dir -r requirements.txt

# 5. Kopieer de applicatiecode naar de container
COPY app ./app

# 6. Documenteer welke poort de applicatie gebruikt
EXPOSE 8000

# 7. Start de FastAPI-applicatie
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]


# 0.0.0.0 zorgt ervoor dat de API ook buiten de container bereikbaar kan zijn.
# app.main:app verwijst naar het Python-bestand main.py, waarin onze FastAPI-app (app) staat.