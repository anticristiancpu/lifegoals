FROM python:3.12-alpine
WORKDIR /app
COPY app.py index.html ./
ENV DATA_FILE=/app/data/goals.json PYTHONUNBUFFERED=1
EXPOSE 8080
CMD ["python", "app.py"]
