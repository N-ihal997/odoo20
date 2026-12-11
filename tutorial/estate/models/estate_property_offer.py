from dateutil.relativedelta import relativedelta
from odoo.exceptions import UserError



from odoo import fields, models, api

class propertyoffer(models.Model):
    _name = 'estate.properties.offer'
    _description = 'Properties.offer'
    _order = "price desc"

    price=fields.Float(string='Price')
    Status=fields.Selection([('Accepted','accepted'),('Refused','refused')],string='Status',copy=False)
    partner_id=fields.Many2one('res.partner',string='partner')
    property_id=fields.Many2one('estate.properties',string='property')
    validity=fields.Integer(string='validity',default=7)
    Deadline=fields.Datetime(string='Dead_line',compute='_compute_deadline',inverse='_inverse_deadline')

    property_type_id=fields.Many2one(related='property_id.property_type')

    _check_offer_price = models.Constraint(
        'CHECK(price> 0)',
        'The best price should be between 0 and 100.',
    )
    # create_date=fields.Date(default=fields.Date.today())

    @api.depends('create_date','validity','Deadline')
    def _compute_deadline(self):
        for record in self:
            if record.create_date:
                val=record.validity
                record.Deadline=record.create_date + relativedelta(days=val)
            else:
                record.create_date=fields.Datetime.now()
                val = record.validity
                record.Deadline = record.create_date + relativedelta(days=val)



    def _inverse_deadline(self):
        for record in self:
            if record.Deadline:
                record.validity=(record.Deadline.date()-record.create_date.date()).days





    def accept_offer(self):
        for record in self:
            if 'Accepted' in record.property_id.offer_id.mapped('Status'):
                raise UserError("Hello choose one acceptance")
            else:
                record.Status='Accepted'
                record.property_id.Buyer=record.partner_id
                record.property_id.selling_price=record.price
                record.property_id.State='Offer accepted'


    def refuse_offer(self):
        for record in self:
                record.Status='Refused'
                return True

    @api.model_create_multi
    def create(self, vals_list):
        offers=super().create(vals_list)
        for offer in offers:
            offer.property_id.State='Offer received'

        return offers





