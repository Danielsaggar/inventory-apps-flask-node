FROM python:3.12

WORKDIR /app

COPY ../../Flask-App /app/
RUN cd /app/

RUN pip install -r /app/requirements.txt

EXPOSE 5000

CMD ["python", "app.py"]
# Deploy