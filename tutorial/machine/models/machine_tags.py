# -*- coding: utf-8 -*-
from odoo import api,fields,models





class MachineTags(models.Model):
    _name = 'machine.tags'
    _description = 'Machine Tags'



    name=fields.Char(string='Tags')
    color = fields.Integer(string="Color Index")

    _check_tags = models.Constraint(
        'unique(name)',
        'The tag name should be unique',
    )


