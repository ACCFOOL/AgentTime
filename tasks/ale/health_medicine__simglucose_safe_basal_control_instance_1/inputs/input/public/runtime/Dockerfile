FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /workspace

COPY public/runtime/requirements.txt /tmp/requirements.txt
RUN python -m pip install --upgrade pip wheel "setuptools<82" \
    && python -m pip install -r /tmp/requirements.txt

COPY . /workspace

# Smoke-test default: evaluate the included starter submission.
CMD ["python", "public/evaluate_public.py", "--submission-dir", "submission_template"]
