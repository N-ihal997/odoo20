# -*- coding: utf-8 -*-

from odoo import models,api,fields

class ResCompany(models.Model):
    _inherit = 'res.company'


    is_required = fields.Boolean(string="Require attachment on confirmation of "
                                     "purchase")

