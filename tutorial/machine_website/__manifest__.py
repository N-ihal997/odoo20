# -*- coding: utf-8 -*-
{
    'name':'machine website',
    'version': '20.0.1.0.0',
    'depends': ['base','portal','website','website_sale'],
    'author':'Amaze',
    'application': True,
    'license':'LGPL-3',
    'data': [
        'data/portal_entry_data.xml',
        'views/customer_services_views.xml',
        'views/service_form_views.xml',
        'views/snippets/machine_template.xml'
    ],
    'assets':{
      'web.assets_frontend' : [
            'machine_website/static/src/xml/category_highlight_content.xml',
            'machine_website/static/src/js/category.js'
      ],
    },
}