# -*- coding: utf-8 -*-


from odoo import fields,api,models

class EmployeeRequest(models.Model):
    _name = 'employee.request'
    _description = "Employee Request"
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'employee_id'


    employee_id=fields.Many2one('hr.employee',
                         string="Created By",
                         tracking=True,
                         required=True)

    material_ids=fields.One2many('employee.materials',
                                 'material_id')

    reference_number = fields.Char(string="Reference Number",
                                   default='New', readonly=True,
                                   copy=False)
    date_of_request=fields.Date(string="Date",
                                default=fields.Date.today(),
                                tracking=True)
    state=fields.Selection([('new','New'),
                            ('submit','Submitted'),
                            ('approved','Approved'),
                            ('rejected','Rejected'),
                            ('cancel','Cancelled'),],
                           default="new")
    requestion_manager_id=fields.Many2one('res.users',
                                          string="Submit to")
    company_id=fields.Many2one('res.company',
                               string='Company',
                               default=lambda self: self.env.user.company_id)


    @api.model_create_multi
    def create(self, vals):
        """To creates a unique sequence no for all machines"""
        for val in vals:
            if val.get('reference_number', ('New')) == ('New'):
                val['reference_number'] = (self.env['ir.sequence']
                                           .next_by_code('employee.request'))
        return super(EmployeeRequest, self).create(vals)


    def submit(self):

