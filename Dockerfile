FROM python:3.12-slim AS app

COPY ./frontend/app.py .
COPY requirements.txt .

RUN python -m pip install --no-cache-dir -r requirements.txt

CMD ["streamlit", "run", "./app.py", "--server.port=8501"]


FROM python:3.12-slim AS api_backend
COPY ./backend/server .
COPY ./backend/data .
CMD ["./server"]
