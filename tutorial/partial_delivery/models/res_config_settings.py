# -*- coding: utf-8 -*-

from odoo import models, fields, api
from ast import literal_eval
from odoo import Command

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'



    user_ids=fields.Many2many('res.users',
                                       relation='user_relation',
                                       column1='user_id',
                                       column2='approver_id',)

    def set_values(self):
        """set value of config settings m2m field"""
        super(ResConfigSettings, self).set_values()
        self.env['ir.config_parameter'].sudo().set_str(
            'stock_settings.user_ids',self.user_ids.ids
        )


    def get_values(self):
        """get value of config settings m2m field"""
        res = super(ResConfigSettings, self).get_values()
        param = self.env['ir.config_parameter'].sudo().get_str(
            'stock_settings.user_ids', default='[]')
        print("List",param)
        res.update(
            # user_ids=[Command.set([param])],
            user_ids=[Command.set(literal_eval(param))],
        )
        return res



