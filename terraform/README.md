# Terraform

This provider-neutral module has a reusable `modules/platform` module, input variables, and outputs. It runs without a cloud account: `terraform init && terraform apply -auto-approve`. Replace the local module resource with approved VPC, Kubernetes, and IAM resources only after provider, account, region, and credential ownership are confirmed. Do not commit cloud credentials or state files.
