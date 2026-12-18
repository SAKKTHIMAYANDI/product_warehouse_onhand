from lxml import etree

from odoo import api, fields, models, tools

# How many warehouse columns the list can show. The SQL view below and the
# wh_1 ... wh_10 fields must match this number.
WAREHOUSE_SLOTS = 10


class WarehouseOnhandReport(models.Model):
    _name = 'warehouse.onhand.report'
    _description = 'On Hand by Warehouse'
    _auto = False
    _order = 'product_id'

    product_id = fields.Many2one('product.product', string='Product', readonly=True)
    company_id = fields.Many2one('res.company', string='Company', readonly=True)

    # Slot i holds the quantity of the i-th active warehouse (ordered by
    # sequence, then id). The list view renames each slot to the warehouse name.
    wh_1 = fields.Float('Warehouse 1', readonly=True, digits='Product Unit of Measure')
    wh_2 = fields.Float('Warehouse 2', readonly=True, digits='Product Unit of Measure')
    wh_3 = fields.Float('Warehouse 3', readonly=True, digits='Product Unit of Measure')
    wh_4 = fields.Float('Warehouse 4', readonly=True, digits='Product Unit of Measure')
    wh_5 = fields.Float('Warehouse 5', readonly=True, digits='Product Unit of Measure')
    wh_6 = fields.Float('Warehouse 6', readonly=True, digits='Product Unit of Measure')
    wh_7 = fields.Float('Warehouse 7', readonly=True, digits='Product Unit of Measure')
    wh_8 = fields.Float('Warehouse 8', readonly=True, digits='Product Unit of Measure')
    wh_9 = fields.Float('Warehouse 9', readonly=True, digits='Product Unit of Measure')
    wh_10 = fields.Float('Warehouse 10', readonly=True, digits='Product Unit of Measure')
    total = fields.Float('Total', readonly=True, digits='Product Unit of Measure')

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        slot_sql = ",\n                ".join(
            f"COALESCE(SUM(CASE WHEN w.rn = {i} THEN q.quantity END), 0) AS wh_{i}"
            for i in range(1, WAREHOUSE_SLOTS + 1)
        )
        self.env.cr.execute(f"""
            CREATE OR REPLACE VIEW {self._table} AS (
                WITH w AS (
                    SELECT id, row_number() OVER (ORDER BY sequence, id) AS rn
                    FROM stock_warehouse
                    WHERE active
                )
                SELECT
                    row_number() OVER (ORDER BY q.product_id, q.company_id) AS id,
                    q.product_id AS product_id,
                    q.company_id AS company_id,
                    {slot_sql},
                    SUM(q.quantity) AS total
                FROM stock_quant q
                JOIN stock_location loc ON loc.id = q.location_id
                JOIN w ON w.id = loc.warehouse_id
                JOIN product_product pp ON pp.id = q.product_id
                WHERE loc.usage = 'internal'
                  AND pp.active
                GROUP BY q.product_id, q.company_id
            )
        """)

    @api.model
    def _get_view(self, view_id=None, view_type='form', **options):
        # Build the warehouse columns on the fly: one column per active
        # warehouse, labelled with the warehouse name, placed before Total.
        arch, view = super()._get_view(view_id, view_type, **options)
        if view_type == 'list':
            warehouses = self.env['stock.warehouse'].sudo().search(
                [], order='sequence, id', limit=WAREHOUSE_SLOTS,
            )
            total_nodes = arch.xpath("//field[@name='total']")
            if total_nodes:
                for index, warehouse in enumerate(warehouses, start=1):
                    total_nodes[0].addprevious(etree.Element(
                        'field',
                        name=f'wh_{index}',
                        string=warehouse.name,
                        sum=warehouse.name,
                    ))
        return arch, view
