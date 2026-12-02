// Copyright (c) 2026, PR Arabia and contributors
// For license information, please see license.txt

frappe.ui.form.on("Evaluation Cycle", {
	setup(frm) {
		frm.set_query("template", "employees", () => ({ filters: { template_type: "Role", is_active: 1 } }));
	},

	onload(frm) {
		if (frm.is_new() && !frm.doc.evaluator) {
			frappe.db.get_value("Employee", { user_id: frappe.session.user, status: "Active" }, "name").then((r) => {
				if (r.message && r.message.name) frm.set_value("evaluator", r.message.name);
			});
		}
		if (frm.is_new() && frm.doc.period) frm.trigger("period");
	},

	period(frm) {
		const ranges = { Q1: [1, 3], Q2: [4, 6], Q3: [7, 9], Q4: [10, 12], H1: [1, 6], H2: [7, 12], "Full Year": [1, 12] };
		const r = ranges[frm.doc.period];
		if (!r) return;
		const year = frm.doc.period_year || new Date().getFullYear();
		if (!frm.doc.period_year) frm.set_value("period_year", year);
		const pad = (n) => String(n).padStart(2, "0");
		frm.set_value("from_date", `${year}-${pad(r[0])}-01`);
		frm.set_value("to_date", `${year}-${pad(r[1])}-${pad(new Date(year, r[1], 0).getDate())}`);
		if (!frm.doc.cycle_name || frm.doc.__auto_name) {
			frm.doc.__auto_name = 1;
			frm.set_value("cycle_name", `${__(frm.doc.period)} ${year}`);
		}
	},

	period_year(frm) {
		frm.trigger("period");
	},

	refresh(frm) {
		if (frm.doc.evaluator) {
			frm.add_custom_button(__("Get My Team"), () =>
				frm.call("get_team").then(() => frm.dirty() && frm.refresh_field("employees"))
			);
		}
		const pending = (frm.doc.employees || []).filter((r) => !r.evaluation).length;
		if (pending) {
			frm.add_custom_button(__("Create Evaluations ({0})", [pending]), () => {
				frm.call("create_evaluations").then((r) => {
					const m = r.message || {};
					frm.reload_doc();
					let msg = __("{0} evaluation(s) created.", [m.created || 0]);
					if ((m.skipped || []).length) msg += "<br><br>" + __("Skipped:") + "<br>" + m.skipped.map(frappe.utils.escape_html).join("<br>");
					frappe.msgprint(msg);
				});
			}).addClass("btn-primary");
		}
		frm.add_custom_button(__("Evaluation Hub"), () => (window.location.href = "/evaluation"));

		if (frm.doc.total_employees) {
			frm.dashboard.add_progress(
				__("Completed"),
				(frm.doc.completed_count / frm.doc.total_employees) * 100,
				__("{0} of {1} submitted", [frm.doc.completed_count, frm.doc.total_employees])
			);
		}
	},
});
