# -*- coding: utf-8 -*-


from odoo import api,fields,models

class ResPartner(models.Model):
    _inherit = "res.partner"


    is_restricted = fields.Boolean(string="Restricted")
    restricted_count = fields.Integer(string="Restricted Count")
    restricted_quantity=fields.Integer(string="Restricted Quantity")