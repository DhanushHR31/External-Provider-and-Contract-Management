#!/bin/bash

# Script to build, tag, and push a Docker image to a container registry.
# Usage:
#   ./docker_upload.sh <image_name> <tag> <repository>
# Example:
#   ./docker_upload.sh ganana 1.0 mydockerhubuser/ganana
#
# This will build the Docker image with tag ganana:1.0,
# tag it as mydockerhubuser/ganana:1.0, and push it to the repository.

set -e

if [ "$#" -ne 3 ]; then
  echo "Usage: $0 <image_name> <tag> <repository>"
  exit 1
fi

IMAGE_NAME=$1
TAG=$2
REPOSITORY=$3

echo "Building Docker image ${IMAGE_NAME}:${TAG}..."
docker build -t ${IMAGE_NAME}:${TAG} .

echo "Tagging image as ${REPOSITORY}:${TAG}..."
docker tag ${IMAGE_NAME}:${TAG} ${REPOSITORY}:${TAG}

echo "Pushing image to repository ${REPOSITORY}:${TAG}..."
docker push ${REPOSITORY}:${TAG}

echo "Docker image uploaded successfully."
