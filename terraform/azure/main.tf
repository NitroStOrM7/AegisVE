data "azurerm_client_config" "current" {}

locals {
  location = "southcentralus"
  prefix   = "aegisve"
  suffix   = substr(md5(data.azurerm_client_config.current.subscription_id), 0, 6)
  tags = {
    project     = "AegisVE"
    environment = "capstone"
    managed_by  = "terraform"
  }
}

resource "azurerm_resource_group" "main" {
  name     = "${local.prefix}-rg"
  location = local.location
  tags     = local.tags
}
