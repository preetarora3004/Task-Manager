variable "environment" { type = string }
variable "data_directory" { type = string }
resource "local_file" "platform_metadata" { filename = "${var.data_directory}/${var.environment}.json"; content = jsonencode({ environment = var.environment, namespace = "task-manager", provisioned_by = "terraform" }) }
output "metadata_file" { value = local_file.platform_metadata.filename }
output "environment" { value = var.environment }
