FROM python:3.12-slim
WORKDIR /app
RUN useradd --uid 10001 --create-home --shell /usr/sbin/nologin apiuser && mkdir /data && chown apiuser:apiuser /data
COPY api.py /app/api.py
USER apiuser
ENV PORTFOLIO_BIND=0.0.0.0 PORTFOLIO_DB=/data/portfolio.sqlite3 PYTHONUNBUFFERED=1
EXPOSE 8080
CMD ["python", "api.py"]
