# butler, the uploader of itch.io, from its official download
FROM debian:13-slim
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl unzip && rm -rf /var/lib/apt/lists/* \
 && curl -fsSL -o /tmp/b.zip https://broth.itch.zone/butler/linux-amd64/LATEST/archive/default \
 && unzip -q /tmp/b.zip -d /opt/butler && chmod +x /opt/butler/butler && rm /tmp/b.zip && /opt/butler/butler -V
ENTRYPOINT ["/opt/butler/butler"]
