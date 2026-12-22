# (Tuỳ chọn) Image để đưa tool lên máy chủ bằng Coolify (Build pack: Dockerfile). Không cần sửa file này,
# trừ khi tool cần phần mềm hệ thống (vd ffmpeg) — thêm vào dòng apt-get bên dưới.
# Bản Python phải giống .python-version (scripts/check.py kiểm tra).
FROM python:3.15-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_SERVER_RUN_ON_SAVE=false \
    STREAMLIT_SERVER_FILE_WATCHER_TYPE=none \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false \
    APP_DEPLOYED=true

# curl cho health check. Phần mềm hệ thống khác thêm vào cuối dòng, vd: curl ffmpeg
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
# requirements.txt tự sinh từ uv.lock -> cài đúng các phiên bản đã khoá
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
RUN useradd --create-home appuser && mkdir -p outputs && chown -R appuser /app/outputs
USER appuser

# Coolify tự đặt PORT = cổng khai ở "Ports Exposes"; chạy ngoài Coolify thì dùng 8501
EXPOSE 8501
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD curl --fail --silent http://localhost:${PORT:-8501}/_stcore/health || exit 1
CMD ["sh", "-c", "exec streamlit run app.py --server.port=${PORT:-8501} --server.address=0.0.0.0"]
