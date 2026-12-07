# -*- coding: utf-8 -*-

from odoo import fields,models


class EmployeeMaterials(models.Model):
    _name='employee.materials'
    _description='Employee Materials'


    product_id=fields.Many2one(
        'product.product',
        string='Product',
    )
    quantity=fields.Integer(String="Quantity")
    medium_of_retrieval = fields.Selection([('po', 'Purchase'),
                                            ('INT', 'Internal transfer')],
                                           Require=True)
    seller_ids=fields.Many2one('res.partner',
                               string='vendors')

    source_location_id=fields.Many2one('stock.location',
                                       string='Source')
    destination_location_id=fields.Many2one('stock.location',
                                            string='Destination')
    material_id=fields.Many2one('employee.request')

