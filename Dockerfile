FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY library ./library
RUN useradd --create-home app && mkdir /data && chown app /data
USER app
ENV DATABASE=/data/library.db
EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "library:create_app()"]
