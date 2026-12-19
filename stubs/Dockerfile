# The stub bank systems as one Lambda image (decision 0063). Synthetic data only: the bank is generated at build
# time from the fixed seed, and the golden-set labels are left out of the image. Built from the repo root:
#   docker buildx build --platform linux/arm64 -f stubs/Dockerfile .
ARG PYTHON_IMAGE=public.ecr.aws/lambda/python:3.12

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
RUN uv export --frozen --no-dev --no-editable --no-hashes --package aml-stubs -o /tmp/requirements.txt \
 && uv pip install --no-sources --no-cache --python-platform "$([ "$TARGETARCH" = amd64 ] && echo x86_64 || echo aarch64)-manylinux2014" --python-version 3.12 \
      --target /opt/app -r /tmp/requirements.txt \
 && uv run --frozen --no-dev --package aml-data aml-data --seed "${SEED}" --out /tmp/bank \
 && mkdir -p /opt/aml && cp /tmp/bank/bank.json /opt/aml/bank.json

FROM ${PYTHON_IMAGE}
COPY --from=build /opt/app ${LAMBDA_TASK_ROOT}
COPY --from=build /opt/aml/bank.json /opt/aml/bank.json
COPY schemas /opt/aml/schemas
ENV AML_BANK_PATH=/opt/aml/bank.json \
    AML_SCHEMAS_DIR=/opt/aml/schemas
CMD ["aml_stubs.lambda_handler.handler"]
