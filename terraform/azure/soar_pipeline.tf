resource "azurerm_log_analytics_workspace" "siem" {
  name                = "${local.prefix}-siem-${local.suffix}"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  sku                 = "PerGB2018"
  retention_in_days   = 30
  tags                = local.tags
}

resource "azurerm_logic_app_workflow" "soar" {
  name                = "${local.prefix}-soar-playbook-${local.suffix}"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  tags                = local.tags
}

resource "azurerm_eventgrid_topic" "anomalies" {
  name                = "${local.prefix}-anomalies-${local.suffix}"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  tags                = local.tags
}
