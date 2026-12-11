    # -*- coding: utf-8 -*-
from odoo import fields,api,models


class ProjectTask(models.Model):
    _inherit = 'project.task'


    sale_order_task_id=fields.Many2one('sale.order',
                                       string="Sale Order")