#!/bin/bash

set -e

# Load environment variables from .env file
if [ -f .env ]; then
  set -a
  source .env
  set +a
fi

# Configuration
GRAYLOG_WEB_PORT="${GRAYLOG_WEB_PORT}"
GRAYLOG_API_URL="http://localhost:${GRAYLOG_WEB_PORT}/api"
GRAYLOG_USERNAME="${GRAYLOG_ROOT_USERNAME}"
GRAYLOG_PASSWORD="${GRAYLOG_ROOT_PASSWORD}"
GRAYLOG_GELF_UDP_PORT="${GRAYLOG_PORT}"

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${YELLOW}Waiting for Graylog to be healthy...${NC}"

# Wait for Graylog to be healthy (max 5 minutes)
MAX_ATTEMPTS=60
ATTEMPT=0

while [ $ATTEMPT -lt $MAX_ATTEMPTS ]; do
  HEALTH_STATUS=$(docker inspect --format='{{.State.Health.Status}}' graylog 2>/dev/null || echo "not_found")
  
  if [ "$HEALTH_STATUS" = "healthy" ]; then
    echo -e "${GREEN}✓ Graylog is healthy${NC}"
    break
  fi
  
  ATTEMPT=$((ATTEMPT + 1))
  echo -e "${YELLOW}Attempt $ATTEMPT/$MAX_ATTEMPTS - Status: $HEALTH_STATUS${NC}"
  sleep 5
done

if [ $ATTEMPT -eq $MAX_ATTEMPTS ]; then
  echo -e "${RED}✗ Graylog failed to become healthy after 5 minutes${NC}"
  exit 1
fi

# Additional wait for API to be fully ready
echo -e "${YELLOW}Waiting for Graylog API to be ready...${NC}"
sleep 10

# Check if input already exists
echo -e "${YELLOW}Checking for existing GELF UDP input...${NC}"

EXISTING_INPUT=$(curl -s -u "${GRAYLOG_USERNAME}:${GRAYLOG_PASSWORD}" \
  -H "Content-Type: application/json" \
  -H "X-Requested-By: cli" \
  "${GRAYLOG_API_URL}/system/inputs" | \
  grep -o '"title":"GELF UDP"' || echo "")

if [ -n "$EXISTING_INPUT" ]; then
  echo -e "${GREEN}✓ GELF UDP input already exists${NC}"
  exit 0
fi

# Create GELF UDP input
echo -e "${YELLOW}Creating GELF UDP input...${NC}"

INPUT_PAYLOAD=$(cat <<EOF
{
  "title": "GELF UDP",
  "type": "org.graylog2.inputs.gelf.udp.GELFUDPInput",
  "global": true,
  "configuration": {
    "bind_address": "0.0.0.0",
    "port": ${GRAYLOG_GELF_UDP_PORT},
    "recv_buffer_size": 262144,
    "decompress_size_limit": 8388608,
    "number_worker_threads": 2,
    "override_source": null
  }
}
EOF
)

RESPONSE=$(curl -s -w "\n%{http_code}" -u "${GRAYLOG_USERNAME}:${GRAYLOG_PASSWORD}" \
  -H "Content-Type: application/json" \
  -H "X-Requested-By: cli" \
  -X POST \
  -d "$INPUT_PAYLOAD" \
  "${GRAYLOG_API_URL}/system/inputs")

HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | sed '$d')

if [ "$HTTP_CODE" -eq 201 ]; then
  echo -e "${GREEN}✓ GELF UDP input created successfully${NC}"
  echo -e "${GREEN}Input ID: $(echo $BODY | grep -o '"id":"[^"]*"' | cut -d'"' -f4)${NC}"
  exit 0
else
  echo -e "${RED}✗ Failed to create GELF UDP input${NC}"
  echo -e "${RED}HTTP Status: $HTTP_CODE${NC}"
  echo -e "${RED}Response: $BODY${NC}"
  exit 1
fi
