# -*- coding: utf-8 -*-
from odoo import models,api,fields


class MachineType(models.Model):
    _name='machine.type'
    _description='Machine Type'
    _inherit = ['mail.thread', 'mail.activity.mixin']


    name=fields.Char(string='Types')

    # _check_types = models.Constraint(
    #     'unique(name)',
    #     'The type name should be unique',
    # )

    _sql_constraints = [
        ('check_types', 'unique(name)', 'The type name should be unique'),
    ]
