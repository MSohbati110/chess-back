#!/bin/bash

set -e

echo "Starting K6 benchmark..."

docker build -t local-k6 -f ./benchmarks/Dockerfile benchmarks

docker run --rm \
  --network host \
  local-k6
