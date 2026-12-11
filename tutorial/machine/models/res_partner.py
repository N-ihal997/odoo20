# -*- coding: utf-8 -*-

from odoo import models,api,fields


class Partners(models.Model):
    _inherit = "res.partner"



    machine_ids=fields.One2many('machine.management',
                               'customer_id',
                               string="Machines")


    def action_archive(self):
        """Archives machine associated with the customer"""
        self.machine_ids.action_archive()
        return super().action_archive()


    def action_unarchive(self):
        """Unarchive machine with unarchiving customer"""
        self.with_context(active_test=False).machine_ids.action_unarchive()
        return super().action_unarchive()


