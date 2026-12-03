# Dockeriziran Meme Generator 🐳🔥

Preprosta spletna aplikacija v Pythonu (Flask + Pillow) za ustvarjanje memov, zapakirana v Docker kontejner.

## Zagon aplikacije z Dockerjem

1. **Gradnja Docker slike:**
   ```bash
   docker build -t meme-generator .
   ```

2. **Zagon kontejnerja:**
   ```bash
   docker run -d -p 5000:5000 --name moj-meme-app meme-generator
   ```

3. Odprite brskalnik na naslovu: `http://localhost:5000`
