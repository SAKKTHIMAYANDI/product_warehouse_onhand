{
    'name': 'Product On Hand by Warehouse',
    'version': '18.0.1.0.0',
    'category': 'Inventory/Inventory',
    'author': 'USA Software Technologies',
    'summary': 'View each product’s on-hand quantity by warehouse with a combined total.',
    'description': '''
Product On Hand by Warehouse provides a consolidated read-only inventory report.
It displays one row per product, up to 10 active warehouse quantity columns,
and a total quantity, grouped by product and company.
    ''',
    'depends': ['stock'],
    'data': [
        'security/ir.model.access.csv',
        'security/security.xml',
        'views/warehouse_onhand_report_views.xml',
    ],
    'images': ['static/description/banner.png'],
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
}
