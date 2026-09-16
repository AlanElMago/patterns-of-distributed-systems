FROM python:3.12-alpine

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN adduser -D python
COPY . .
RUN chown -R python:python /app

USER python

CMD ["python", \
     "-m", "gunicorn", "main:app", \
     "--bind", "0.0.0.0:42000", \
     "--config", "python:config"]
