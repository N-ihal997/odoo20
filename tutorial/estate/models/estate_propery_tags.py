from odoo import models, fields, api

class propertytag(models.Model):
    _name = 'estate.properties.tag'
    _description = 'Properties.tag'
    _order = "name"

    name = fields.Char(string="Tags")
    color = fields.Integer(string="Color Index")
    _check_tags = models.Constraint(
        'unique(name)',
        'The tag name should be unique',
    )


