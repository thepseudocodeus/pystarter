FROM python:3.11-slim

RUN apt-get update && apt-get install -y \ 
    git \ 
    curl \ 
    build-essential \ 
    libssl-dev \ 
    libffi-dev     && rm -rf /var/lib/apt/lists/*

ENV POETRY_HOME="/opt/poetry"
ENV PATH="$POETRY_HOME/bin:$PATH"
RUN curl -sSL https://install.python-poetry.org | python3 -

WORKDIR /workspace

COPY pyproject.toml poetry.lock* /workspace/

RUN poetry install --no-root

COPY . /workspace

CMD ["bash"]
