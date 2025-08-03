# create docker image for nginx web server to serve helm charts from a local helm repository
FROM nginx:latest
# Install necessary packages
RUN apt-get update && apt-get install -y \
    curl \
    gnupg \
    lsb-release \
    && rm -rf /var/lib/apt/lists/*
# Add the Helm repository
RUN curl https://baltocdn.com/helm/signing.asc | gpg --dearmor -o /usr/share/keyrings/helm-archive-keyring.gpg
RUN echo "deb [signed-by=/usr/share/keyrings/helm-archive-keyring.gpg] https://baltocdn.com/helm/stable/debian/ all main" | tee /etc/apt/sources.list.d/helm-stable-debian.list
# Install Helm
RUN apt-get update && apt-get install -y helm && rm -rf /var/lib/apt/lists/*
# Copy the Helm chart repository configuration

# Ensure charts directory exists and create required directories for nginx
RUN mkdir -p /usr/share/nginx/html/charts \
    && mkdir -p /var/cache/nginx \
    && mkdir -p /var/run/nginx \
    && mkdir -p /var/log/nginx \
    && chown -R nginx:nginx /var/cache/nginx \
    && chown -R nginx:nginx /var/run/nginx \
    && chown -R nginx:nginx /var/log/nginx

# Generate Helm repository index for all hosts (create empty index.yaml)
RUN helm repo index /usr/share/nginx/html/charts --url http://localhost/charts || true \
    && if [ ! -f /usr/share/nginx/html/charts/index.yaml ]; then \
        echo "apiVersion: v1" > /usr/share/nginx/html/charts/index.yaml && \
        echo "entries: {}" >> /usr/share/nginx/html/charts/index.yaml && \
        echo "generated: $(date -u +%Y-%m-%dT%H:%M:%S.%fZ)" >> /usr/share/nginx/html/charts/index.yaml; \
    fi \
    && ls -la /usr/share/nginx/html/charts/ \
    && cat /usr/share/nginx/html/charts/index.yaml \
    && chown nginx:nginx /usr/share/nginx/html/charts/index.yaml
COPY ./nginx.conf /etc/nginx/nginx.conf
EXPOSE 80
# Healthcheck to ensure Nginx is running
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s \
    CMD curl -f http://localhost/ || exit 1
# Metadata
LABEL org.opencontainers.image.title="Helm Chart Repository" \
      org.opencontainers.image.description="Docker image for serving Helm charts via Nginx" \
      org.opencontainers.image.version="1.0" \
      org.opencontainers.image.authors="Anton Stankov"
# Set the working directory
WORKDIR /usr/share/nginx/html/charts
# Set the entrypoint to Nginx
ENTRYPOINT ["nginx", "-g", "daemon off;"]
# Set the user to run the container
USER nginx
# Switch to root for system configuration
USER root

ENV TZ=UTC
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

RUN apt-get update && apt-get install -y locales && rm -rf /var/lib/apt/lists/*
ENV LANG=C.UTF-8
RUN echo "LANG=$LANG" > /etc/locale.conf && locale-gen $LANG

# Switch back to nginx user
USER nginx