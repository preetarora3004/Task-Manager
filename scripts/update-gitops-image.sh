#!/usr/bin/env bash
set -euo pipefail
IMAGE="${1:?image reference required}"
echo "GitOps image update requested for $IMAGE"
echo "Configure a protected GitOps repository and replace the image tag through a reviewed commit."
