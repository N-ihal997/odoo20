from pip._internal import req
from polib import default_encoding

from odoo import models, fields, api
from dateutil.relativedelta import relativedelta
from odoo.exceptions import UserError
from odoo.exceptions import ValidationError



class properties(models.Model):
    _name = 'estate.properties'
    _description='properties'
    _order = "id desc"






    name = fields.Char(string='Title',required=True)
    property_description=fields.Char(string='Description')
    postcode=fields.Integer(string='Postcode')
    Date=fields.Datetime("Available from", default=fields.Datetime.now()+relativedelta(months=+3))
    expected_price=fields.Float(string='Expected Price')
    selling_price=fields.Float(string='selling Price',readonly=True)
    Bedrooms= fields.Float(string='Bedrooms',default=4)
    Living_area=fields.Float(string='Living Area(sqm)',default=0)
    facades=fields.Float(string='Facades',default=0)
    Garages=fields.Boolean(string='Garage',default=False,onchange='onchange_garden')
    Garden = fields.Boolean(string='Garden', default=False)
    Garden_area=fields.Float(string='Garden Area(sqm)',default=0)
    Garden_orientation=fields.Selection([("Select","select"),("Value1","value1"),("Value2","value2")],string='Garden Orientation')
    State=fields.Selection([("New","new"),("Offer received","offer received"),("Offer accepted","offer accepted"),("Sold","sold"),("Cancelled","cancelled")],string='State',default="New",required=True,copy=False)
    Active = fields.Boolean(string='Active', default=False)
    property_type=fields.Many2one('estate.properties.type',string='Property Type',required=True)
    tags=fields.Many2many('estate.properties.tag',string='Tags')
    # S

    # s

    partner = fields.Many2one("res.users", string="sales person" ,default=lambda self: self.env.user.id)
    Buyer = fields.Many2one("res.partner", string="Buyer")

    offer_id=fields.One2many('estate.properties.offer',"property_id")


    total_area=fields.Float(string='Total Area',compute='compute_area')
    best_price=fields.Float(string='Best Price',compute='compute_best')

    _check_expected_price = models.Constraint(
        'CHECK(expected_price > 0)',
        'The best price should be between 0 and 100.',
    )



    @api.depends("Living_area","Garden_area")
    def compute_area(self):
        for record in self:
            record.total_area=record.Living_area + record.Garden_area


    @api.depends("offer_id.price")
    def compute_best(self):
        for record in self:
            record.best_price=max(record.offer_id.mapped("price"),default=0)


    @api.onchange('Garden')
    def onchange_garden(self):
        for record in self:
            if record.Garden:
                record.Garden_area=10
                record.Garden_orientation="Value1"
            else:
                record.Garden_area = 0
                record.Garden_orientation = 'Select'


    def sold(self):
        for record in self:
            if record.State=='Cancelled':
                raise UserError("Invalid action magician cant do it")
            else:
                record.State = 'Sold'
                return True




    def cancel(self):
        for record in self:
            if record.State=='Sold':
                raise UserError("Invalid action magician cant do it")
            else:
                record.State='Cancelled'
                return True





    @api.constrains('selling_price','expected_price')
    def python_constraint(self):
        for record in self:
            if record.selling_price < 0.9*record.expected_price and record.selling_price!=0:
                raise ValidationError("The selling price should be 90% less than the expected price")

    @api.ondelete(at_uninstall=False)
    def delete_properties(self):
            if self.State not in ['New','Cancelled']:
                raise UserError("hello please dont delete you cant hahaha.....")

    # @api.model
    # def create(self, vals):
    #     self.env['estate.properties'].browse(vals['property_id']).check_granting()
    #     return super(properties, self).create(vals)










