# Uporaba uradne osnovne slike Python
FROM python:3.12-slim

# Namestitev sistemske pisave za lep izris besedila na slikah
RUN apt-get update && apt-get install -y fonts-dejavu-core && rm -rf /var/lib/apt/lists/*

# Nastavitev delovnega direktorija
WORKDIR /app

# Kopiranje datoteke z odvisnostmi in namestitev
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Kopiranje preostale kode v kontejner
COPY . .

# Nastavitev okoljske spremenljivke in odprtje porta
ENV PORT=5000
EXPOSE 5000

# Zagon aplikacije
CMD ["python", "app.py"]
