FROM python:3.12-slim
RUN pip install --no-cache-dir prometheus-client==0.21.0
COPY app.py /app/app.py
USER 65534
EXPOSE 8080 9100
CMD ["python", "/app/app.py"]
