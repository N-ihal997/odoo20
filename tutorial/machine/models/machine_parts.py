# -*- coding: utf-8 -*-

from odoo import fields,models

class MachineParts(models.Model):

    _name = 'machine.parts'
    _description = 'Machine Parts'

    quantity = fields.Integer(string="Quantity")
    unit=fields.Many2one('uom.uom')
    product_id=fields.Many2one('product.product',
                               string="Product",
                               required=True)
    component_id=fields.Many2one('machine.management')
    service_parts_id=fields.Many2one('machine.service')



