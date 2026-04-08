FROM python:3.12-slim AS backend
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ .
RUN mkdir -p uploads

FROM node:20-slim AS frontend
WORKDIR /app
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm install
COPY frontend/ .
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
COPY --from=backend /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=backend /usr/local/bin/uvicorn /usr/local/bin/uvicorn
COPY backend/ .
COPY --from=frontend /app/dist /frontend/dist
RUN mkdir -p uploads

ENV APP_ENV=development
ENV DB_DRIVER=sqlite
ENV DB_NAME=table_order
ENV JWT_SECRET_KEY=docker-dev-secret-change-in-prod
ENV CORS_ORIGINS=*
ENV LOG_LEVEL=INFO

EXPOSE 8000

CMD ["sh", "-c", "python seed.py && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
