# Start services
make up

# Run benchmark
./scripts/run-benchmark.sh

# fix .env for the production

# Automatic code formatter & linter
ruff format .
ruff check .
