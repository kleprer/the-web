FROM python:3.11-slim AS backend
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/app /app
RUN mkdir -p /data /app/uploads
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

FROM backend AS tests
WORKDIR /workspace
COPY backend/app /workspace/backend/app
COPY tests /workspace/tests
ENV S3_ACCESS_KEY="" S3_SECRET_KEY="" DATABASE_URL="sqlite://" SECRET_KEY="isolated-test-key"
CMD ["python", "-m", "pytest", "tests", "-v"]

FROM node:20-alpine AS frontend-build
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
ENV CI=true
RUN npm run build

FROM nginx:alpine AS app
COPY --from=frontend-build /frontend/build /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
