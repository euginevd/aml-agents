# The stub bank systems as one Lambda image (decision 0063). Synthetic data only: the bank is generated at build
# time from the fixed seed, and the golden-set labels are left out of the image. Built from the repo root:
#   docker buildx build --platform linux/arm64 -f stubs/Dockerfile .
# Pinned by digest (multi-arch index) so a rebuild gets the same base; bump tag and digest together.
ARG PYTHON_IMAGE=public.ecr.aws/lambda/python:3.12@sha256:ac81fb445707cc12a7779355c6665683dbe1b52df528b67d87965cce11726fc1

FROM --platform=$BUILDPLATFORM ${PYTHON_IMAGE} AS build
ARG TARGETARCH
ARG SEED=2026
RUN pip install --no-cache-dir uv==0.11.32
WORKDIR /src
COPY pyproject.toml uv.lock ./
COPY app ./app
COPY data ./data
COPY stubs ./stubs
COPY evals/pyproject.toml ./evals/pyproject.toml
COPY schemas ./schemas
# Third-party packages install only if their hashes match uv.lock; the repo's own packages follow, without deps.
RUN uv export --frozen --no-dev --no-editable --no-emit-workspace --package aml-stubs -o /tmp/requirements.txt \
 && uv export --frozen --no-dev --no-editable --no-hashes --only-emit-workspace --package aml-stubs -o /tmp/workspace.txt \
 && uv pip install --no-sources --no-cache --require-hashes --python-platform "$([ "$TARGETARCH" = amd64 ] && echo x86_64 || echo aarch64)-manylinux2014" --python-version 3.12 \
      --target /opt/app -r /tmp/requirements.txt \
 && uv pip install --no-sources --no-cache --no-deps --python-platform "$([ "$TARGETARCH" = amd64 ] && echo x86_64 || echo aarch64)-manylinux2014" --python-version 3.12 \
      --target /opt/app -r /tmp/workspace.txt \
 && uv run --frozen --no-dev --package aml-data aml-data --seed "${SEED}" --out /tmp/bank \
 && mkdir -p /opt/aml && cp /tmp/bank/bank.json /opt/aml/bank.json

FROM ${PYTHON_IMAGE}
COPY --from=build /opt/app ${LAMBDA_TASK_ROOT}
COPY --from=build /opt/aml/bank.json /opt/aml/bank.json
COPY schemas /opt/aml/schemas
ENV AML_BANK_PATH=/opt/aml/bank.json \
    AML_SCHEMAS_DIR=/opt/aml/schemas
CMD ["aml_stubs.lambda_handler.handler"]
