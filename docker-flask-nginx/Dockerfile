FROM python:3.15-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
RUN useradd --system --no-create-home --uid 10001 --shell /usr/sbin/nologin appuser
USER appuser
EXPOSE 5000
CMD ["python", "app.py"]
