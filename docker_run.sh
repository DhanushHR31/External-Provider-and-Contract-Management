#!/bin/bash

# Script to build and run the Docker container for the sahayogi project

IMAGE_NAME="sahayogi_api"
CONTAINER_NAME="sahayogi_api"
HOST_PORT=8000
CONTAINER_PORT=8000

# Remove existing container if running
if [ "$(docker ps -aq -f name=${CONTAINER_NAME})" ]; then
    echo "Removing existing container ${CONTAINER_NAME}..."
    docker rm -f ${CONTAINER_NAME}
fi

# Build the Docker image
echo "Building Docker image ${IMAGE_NAME}..."
docker build -t ${IMAGE_NAME} ./sahayogi

# Run the Docker container
echo "Running Docker container ${CONTAINER_NAME}..."
docker run -d --name ${CONTAINER_NAME} -p ${HOST_PORT}:${CONTAINER_PORT} ${IMAGE_NAME}

echo "Docker container ${CONTAINER_NAME} is running and accessible at http://localhost:${HOST_PORT}"
