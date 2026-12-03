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
    unit = fields.Many2one('uom.uom')
    medium_of_retrieval = fields.Selection([('po', 'Purchase'),
                                            ('INT', 'Internal transfer')],
                                           Require=True)
    seller_ids=fields.Many2many('res.partner',
                               string='vendors')
    source_location_id=fields.Many2one('stock.warehouse',string='Source')
    destination_location_id=fields.Many2one('stock.warehouse',string='Destination')
    material_id=fields.Many2one('employee.request')