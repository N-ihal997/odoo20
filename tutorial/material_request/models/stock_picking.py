# -*- coding: utf-8 -*-


from odoo import api,fields,models


class StockPicking(models.Model):
    _inherit = 'stock.picking'


    request_id=fields.Many2one('stock.picking')
