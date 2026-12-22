# -*- coding: utf-8 -*-
{
    'name':'machines',
    'version':'20.0.1.0.0',
    'category':'machines/Machines',
    'summary':'Manages machines easily',
    'description':"""
    This module contain the machine master management
    """,
    'depends':['base','sale','mail','account'],
    'data':[
        'security/machine_management_groups.xml',
        'security/ir.access.csv',
        'data/ir_sequence_data.xml',
        'data/machine_type_demo.xml',
        'data/service_product_demo.xml',
        'data/mail_template_close.xml',
        'data/ir_cron_data_service.xml',
        'data/portal_entry_data.xml',
        'report/ir_actions_report.xml',
        'report/ir_actions_report_templates.xml',
        'views/machine_management_views.xml',
        'views/machine_transfer_views.xml',
        'views/machine_type_views.xml',
        'views/machine_tags_views.xml',
        'views/machine_service_views.xml',
        'views/res_partner_views.xml',
        'views/machine_parts_views.xml',
        'wizard/machine_transfer_report_wizard_views.xml',
        'views/service_form_views.xml',
        'views/customer_services_views.xml',
        'views/machine_menu.xml',
    ],
    'assets': {
            'web.assets_backend': [
                  'machine/static/src/js/action_manager.js'
            ],
    },
    'author':'Amaze_group',
    'application':True,
    'license':'LGPL-3',

}



