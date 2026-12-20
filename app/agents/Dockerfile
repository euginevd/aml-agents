# One AgentCore Runtime image per agent (decision 0067). AgentCore Runtime runs linux/arm64 and calls the
# container on port 8080 (/invocations, /ping). Built from the repo root:
#   docker buildx build --platform linux/arm64 -f app/agents/Dockerfile --build-arg AGENT=triage .
# Pinned by digest (multi-arch index) so a rebuild gets the same base; bump tag and digest together.
ARG PYTHON_IMAGE=python:3.12-slim-bookworm@sha256:632b142d1919e68b62ff253ce73cec78dc0ea7ae7809f096f50e36311ac3d0b2

FROM --platform=$BUILDPLATFORM ${PYTHON_IMAGE} AS build
ARG TARGETARCH
ARG AGENT
RUN pip install --no-cache-dir uv==0.11.32
WORKDIR /src
COPY pyproject.toml uv.lock ./
COPY app ./app
COPY data/pyproject.toml ./data/pyproject.toml
COPY stubs/pyproject.toml ./stubs/pyproject.toml
COPY evals/pyproject.toml ./evals/pyproject.toml
# Third-party packages install only if their hashes match uv.lock; the repo's own packages follow, without deps.
RUN uv export --frozen --no-dev --no-editable --no-emit-workspace --package "aml-agent-${AGENT}" -o /tmp/requirements.txt \
 && uv export --frozen --no-dev --no-editable --no-hashes --only-emit-workspace --package "aml-agent-${AGENT}" -o /tmp/workspace.txt \
 && uv venv /opt/venv \
 && VIRTUAL_ENV=/opt/venv uv pip install --no-sources --no-cache --require-hashes \
      --python-platform "$([ "$TARGETARCH" = amd64 ] && echo x86_64 || echo aarch64)-manylinux2014" -r /tmp/requirements.txt \
 && VIRTUAL_ENV=/opt/venv uv pip install --no-sources --no-cache --no-deps \
      --python-platform "$([ "$TARGETARCH" = amd64 ] && echo x86_64 || echo aarch64)-manylinux2014" -r /tmp/workspace.txt

FROM ${PYTHON_IMAGE}
ARG AGENT
COPY --from=build /opt/venv /opt/venv
COPY schemas /opt/aml/schemas
COPY app/agents/${AGENT} /opt/aml/agents/${AGENT}
ENV PATH=/opt/venv/bin:$PATH \
    AML_AGENT=${AGENT} \
    AML_AGENTS_DIR=/opt/aml/agents \
    AML_SCHEMAS_DIR=/opt/aml/schemas \
    AML_MODEL=bedrock
USER 10001
EXPOSE 8080
# opentelemetry-instrument sends the Strands spans to AgentCore Observability, which online evaluation reads (decision 0075).
CMD ["opentelemetry-instrument", "python", "-m", "aml_runtime.serve"]
