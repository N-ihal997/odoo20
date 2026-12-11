# -*- coding: utf-8 -*-

from odoo import fields,models,api


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'



    request_line_id=fields.Many2one('employee.request')