# One AgentCore Runtime image per agent (decision 0067). AgentCore Runtime runs linux/arm64 and calls the
# container on port 8080 (/invocations, /ping). Built from the repo root:
#   docker buildx build --platform linux/arm64 -f app/agents/Dockerfile --build-arg AGENT=triage .
ARG PYTHON_IMAGE=python:3.12-slim-bookworm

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
RUN uv export --frozen --no-dev --no-editable --no-hashes --package "aml-agent-${AGENT}" -o /tmp/requirements.txt \
 && uv venv /opt/venv && VIRTUAL_ENV=/opt/venv uv pip install --no-sources --no-cache \
      --python-platform "$([ "$TARGETARCH" = amd64 ] && echo x86_64 || echo aarch64)-manylinux2014" -r /tmp/requirements.txt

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
