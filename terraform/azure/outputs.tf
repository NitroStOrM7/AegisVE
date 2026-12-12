output "dashboard_url" {
  value = "https://${azurerm_container_app.dashboard.ingress[0].fqdn}"
}

output "soar_logic_app_endpoint" {
  value = azurerm_logic_app_workflow.soar.access_endpoint
}

output "acr_login_server" {
  value = azurerm_container_registry.acr.login_server
}

output "relay_vm_public_ip" {
  value = azurerm_public_ip.vm.ip_address
}

output "oscal_storage_account" {
  value = azurerm_storage_account.oscal.name
}
