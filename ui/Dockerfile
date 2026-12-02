FROM python:3.12-slim

WORKDIR /app

ENV PYTHONUNBUFFERED = 1 

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY streamlit_app.py .

RUN useradd --create-home appuser && chown -R appuser /app

USER appuser

EXPOSE 8501

CMD ["streamlit", "run", "streamlit_app.py", \
     "--server.port=8501", "--server.address=0.0.0.0", \
     "--browser.gatherUsageStats=false"]



