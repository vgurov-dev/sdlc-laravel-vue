variable "cloud_id" {
  type        = string
  description = "Yandex Cloud cloud id"
}

variable "folder_id" {
  type        = string
  description = "Dedicated folder for ephemeral stands (service account has rights ONLY here)"
}

variable "zone" {
  type    = string
  default = "ru-central1-a"
}

variable "subnet_id" {
  type        = string
  description = "Subnet in the stands VPC (isolated from anything production)"
}

variable "stand_id" {
  type        = string
  description = "Stand id, e.g. pr-42"
  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9-]{0,30}$", var.stand_id))
    error_message = "stand_id must match ^[a-z0-9][a-z0-9-]{0,30}$."
  }
}

variable "expires_at" {
  type        = string
  description = "Unix epoch after which TTL cleanup destroys the VM"
}

variable "cores" {
  type    = number
  default = 2
}

variable "memory_gb" {
  type    = number
  default = 4
}

variable "core_fraction" {
  type    = number
  default = 50
}

variable "disk_gb" {
  type    = number
  default = 20
}

variable "preemptible" {
  type    = bool
  default = true
}

variable "ssh_public_key" {
  type        = string
  description = "Public key of the CI deploy user (private key lives in the runner, not in git)"
}
