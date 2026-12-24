/** @odoo-module **/
import { renderToElement } from "@web/core/utils/render";
import { Interaction } from "@web/public/interaction";
import { registry } from "@web/core/registry";
import { rpc } from "@web/core/network/rpc";

export class GetMachines extends Interaction {
    static selector = ".categories_section";

    async willStart() {
        this.result = await rpc("/get_machines", {});
    }

    start() {

        if (this.result) {
            const content = renderToElement("machine_website.machine_data", {
                result: this.result,
            });

            const container = this.el.querySelector(".machines_container") || this.el;
            container.replaceChildren(content);
        }
    }
}

registry.category("public.interactions").add("machine_website.GetMachines", GetMachines);




