Copy-Item .env.example .env -Force
docker compose up --build -d
docker compose ps
