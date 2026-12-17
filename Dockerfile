FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 SMARTRETAIL_PUBLIC=1 SMARTRETAIL_DB=/data/smartretail.sqlite3
COPY app.py store.py translations.py requirements.txt ./
COPY static ./static
RUN mkdir -p /data
EXPOSE 8000
CMD ["python", "app.py"]
