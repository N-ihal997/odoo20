# -*- coding: utf-8 -*-


from odoo import api,models,fields


class PurchaseOrder(models.Model):
    _inherit='purchase.order'


    request_id=fields.Many2one('employee.request')