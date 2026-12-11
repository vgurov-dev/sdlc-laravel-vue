output "stand_ip" {
  value       = yandex_compute_instance.stand.network_interface[0].nat_ip_address
  description = "Public IP of the stand VM (feed into Ansible deploy-stand.yml as target host)"
}

output "stand_name" {
  value = yandex_compute_instance.stand.name
}
