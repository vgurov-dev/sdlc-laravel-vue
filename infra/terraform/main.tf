# Skeleton for stage 4: ephemeral VMs for PR stands on an API cloud (Yandex Cloud by default).
# Plain Terraform (NOT OpenTofu: OpenTofu's registry dropped the Yandex Cloud and Cloud.ru providers).
# Providers are fetched through an RF mirror — see .terraformrc.example and docs/infra/terraform-rf-guide.md.
# Lifecycle in CI: `apply` -> tests -> `destroy` in a job with `if: always()` + nightly TTL cleanup by labels.
# This configuration creates DEV/STAND resources only, in a dedicated folder. Never production.

terraform {
  required_version = ">= 1.9.0"

  required_providers {
    yandex = {
      source  = "yandex-cloud/yandex"
      version = ">= 0.120, < 1.0"
    }
  }

  # Remote state in Object Storage (S3-compatible). Fill in backend.hcl, run: terraform init -backend-config=backend.hcl
  backend "s3" {}
}

provider "yandex" {
  # Auth: env YC_SERVICE_ACCOUNT_KEY_FILE (service account limited to the stands folder) — never commit keys.
  cloud_id  = var.cloud_id
  folder_id = var.folder_id
  zone      = var.zone
}

locals {
  name = "stand-${var.stand_id}"
  labels = {
    purpose    = "ephemeral-stand"
    stand_id   = var.stand_id
    expires_at = var.expires_at # unix epoch; TTL cleanup deletes anything past it
    managed_by = "terraform"
  }
}

data "yandex_compute_image" "ubuntu" {
  family = "ubuntu-2404-lts"
}

resource "yandex_compute_instance" "stand" {
  name                      = local.name
  platform_id               = "standard-v3"
  labels                    = local.labels
  allow_stopping_for_update = true

  resources {
    cores         = var.cores
    memory        = var.memory_gb
    core_fraction = var.core_fraction
  }

  scheduling_policy {
    preemptible = var.preemptible # ~3x cheaper; fine for short-lived stands
  }

  boot_disk {
    initialize_params {
      image_id = data.yandex_compute_image.ubuntu.id
      size     = var.disk_gb
      type     = "network-ssd"
    }
  }

  network_interface {
    subnet_id = var.subnet_id
    nat       = true
  }

  metadata = {
    ssh-keys = "deploy:${var.ssh_public_key}"
  }
}
