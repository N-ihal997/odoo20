# -*- coding: utf-8 -*-

from odoo import models, fields, api


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'


    is_required=fields.Boolean(related="company_id.is_required",
                               readonly=False
                              )