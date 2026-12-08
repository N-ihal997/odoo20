# -*- coding: utf-8 -*-


from odoo import models,fields,api


class ProductTemplate(models.Model):
    _inherit = 'product.template'



    is_partial_delivery=fields.Boolean(string="Allow Partial delivery",
                                       default=False,)



