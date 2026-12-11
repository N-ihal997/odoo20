
from odoo import models, fields, api

class propertytype(models.Model):
    _name = 'estate.properties.type'
    _description = 'properties.type'
    _order = "name"


    # _rec_name = 'typename'

    name=fields.Char(string='Type')
    property_id=fields.One2many('estate.properties','property_type')
    Sequence=fields.Integer('sequence',default=1,help="Used to order stages")
    offer_id=fields.One2many('estate.properties.offer','property_type_id',string='Offer')
    offer_count=fields.Integer(string='Offer Count',compute='count_offer')











    _check_types = models.Constraint(
        'unique(name)',
        'The type name should be unique',
    )

    @api.depends('offer_id')
    def count_offer(self):
        for record in self:
            record.offer_count=len(record.offer_id)
