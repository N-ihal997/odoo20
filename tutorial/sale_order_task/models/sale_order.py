# -*- coding: utf-8 -*-

from odoo import api, models, fields
from odoo import Command
from markupsafe import Markup
from odoo.exceptions import ValidationError


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    project_id = fields.Many2one('project.project',
                                 string="Project", )

    related_task_ids = fields.Many2many('project.task',
                                        string="Related tasks",
                                        compute="_compute_existing_task_showing")
    task_count = fields.Integer(string="Task count",
                                compute="_compute_tasks_of_project")
    sale_order_ids=fields.One2many('project.task',
                                   'sale_order_task_id')

    @api.depends('project_id')
    def _compute_existing_task_showing(self):
        """To retrieve the existing tasks of the selected project"""
        tasks = self.project_id.task_ids
        print(tasks)
        for record in self:
            record.write({
                'related_task_ids': [Command.link(id) for id in tasks.ids]
            })

    @api.depends('related_task_ids')
    def _compute_tasks_of_project(self):
        """To compute no.of tasks"""
        self.task_count = len(self.mapped('related_task_ids'))

    def create_sale_order_task(self):
        """Function to create a task and subtask for the selected project"""
        self.ensure_one()

        amount = sorted(set(self.order_line.mapped('price_subtotal')))
        n = len(amount)
        priority_of_task = {}
        for i, amt in enumerate(amount):
            if n == 1:
                priority_of_task[amt] = 3
            else:
                priority_of_task[amt] = (i * 3 // (n - 1))
        sub_task = []
        for record in self.order_line:
            sub_task.append({
                'name': f"{record.product_id.name}-Qty:{record.product_uom_qty}",
                'project_id': self.project_id.id,
                'user_ids': [Command.set(self.user_id.ids)],
                'priority': priority_of_task[record.price_subtotal]
            })
        self.env['project.task'].create({
            'name': f"SO {self.name}-{self.partner_id.name}",
            'project_id': self.project_id.id,
            'user_ids': [Command.set(self.user_id.ids)],
            'description': Markup("<div><h1>SO-{name}</h1>"
                                  "<p>Task of project {project} for the customer"
                                  " {partner}</p></div>"
                                  ).format(
                name=self.name,
                project=self.project_id.name,
                partner=self.partner_id.name
            ),
            'sale_order_task_id': self.id,
            'child_ids': [Command.create(vals) for vals in sub_task]
        })

    def view_tasks_and_subtasks(self):
        """Function to view the tasks and subtasks"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'view Tasks',
            'res_model': 'project.task',
            'view_mode': 'kanban,list,form',
            'domain': [
                ('project_id', '=', self.project_id.id),
            ],
            'target': 'current',
        }


