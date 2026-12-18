from odoo import api, models


class StockWarehouse(models.Model):
    _inherit = 'stock.warehouse'

    # The report builds its columns from the warehouses and Odoo caches view
    # definitions, so refresh the cache when a warehouse is added, renamed,
    # reordered, archived or deleted.

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        self.env.registry.clear_cache()
        return records

    def write(self, vals):
        result = super().write(vals)
        if {'name', 'sequence', 'active'} & set(vals):
            self.env.registry.clear_cache()
        return result

    def unlink(self):
        result = super().unlink()
        self.env.registry.clear_cache()
        return result
