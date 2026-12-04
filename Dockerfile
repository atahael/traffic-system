FROM python:3.13-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8501

RUN apt-get update \
    && apt-get install -y --no-install-recommends postgresql-15 \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 10001 mourchid

WORKDIR /app
COPY requirements-cloud.txt requirements.txt ./
RUN pip install --no-cache-dir -r requirements-cloud.txt && pip check
COPY traffic_system ./traffic_system
COPY .streamlit ./.streamlit

USER mourchid
EXPOSE 8501
CMD ["python", "-m", "traffic_system.cloud_runtime"]
