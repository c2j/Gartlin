#!/bin/bash
# Build script for Linux targets using vcpkg with fallback support

# 如果当前目录下有Dockerfile.nos，则使用Dockerfile.nos
if [ -f "Dockerfile.pkg-linux" ]; then
    echo "Using Dockerfile.pkg-linux"
    DOCKERFILE="Dockerfile.pkg-linux"
else
    cd ..
fi  

mkdir -p dist/linux

docker build -f Dockerfile.pkg-linux -t pwperfjs-pkg-linux .
docker create --name pwperfjs-container pwperfjs-pkg-linux
docker cp pwperfjs-container:/app/pwperf-linux dist/linux/pwperf-linux
docker cp pwperfjs-container:/app/dot_local-browsers.tar dist/linux/dot_local-browsers.tar
docker rm pwperfjs-container
