FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

# 直接運行 Python 腳本，讓腳本內部處理端口
CMD ["python", "main.py"]
