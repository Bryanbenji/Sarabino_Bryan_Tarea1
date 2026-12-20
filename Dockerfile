FROM python:3.12-slim
ARG VERSION=2.0
RUN case "$VERSION" in 1.0|2.0) ;; *) exit 1 ;; esac
ENV APP_VERSION=$VERSION MAINTENANCE_MODE=false PYTHONDONTWRITEBYTECODE=1
WORKDIR /portal
COPY app/main.py app/__init__.py ./app/
USER 10001:10001
EXPOSE 8080
CMD ["python", "-m", "app.main"]
